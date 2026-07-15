import uuid
import json
import httpx
import asyncio
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from backend.database.connection import get_db
from backend.database.models import User, ChatSession, ChatMessage, UserSettings
from backend.authentication.auth import get_current_user
from backend.vector_database.chroma_store import ChromaStore
from backend.embeddings.generator import EmbeddingGenerator
from backend.retrieval.engine import RetrievalEngine
from config import settings
from settings import logger

router = APIRouter(prefix="/chats", tags=["AI Chat Portal"])

class SessionIn(BaseModel):
    title: str
    project_id: Optional[int] = None
    folder: Optional[str] = None

class MessageIn(BaseModel):
    content: str
    use_rag: Optional[bool] = True

# Helper to retrieve active user settings or fallback to env variables
async def get_active_settings(user_id: int, db: AsyncSession) -> Dict[str, Any]:
    result = await db.execute(select(UserSettings).where(UserSettings.user_id == user_id))
    us = result.scalars().first()
    
    provider = "local"
    model = "mock-model"
    openai_key = settings.OPENAI_API_KEY
    gemini_key = settings.GEMINI_API_KEY
    claude_key = settings.CLAUDE_API_KEY
    system_instruction = "You are UPSC Master, a premium academic assistant for civil services preparation."
    
    if us:
        provider = us.active_provider
        model = us.active_model
        if us.openai_key: openai_key = us.openai_key
        if us.gemini_key: gemini_key = us.gemini_key
        if us.claude_key: claude_key = us.claude_key
        if us.system_instruction: system_instruction = us.system_instruction
        
    return {
        "provider": provider,
        "model": model,
        "openai_key": openai_key,
        "gemini_key": gemini_key,
        "claude_key": claude_key,
        "system_instruction": system_instruction
    }

@router.get("")
async def list_sessions(
    project_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(ChatSession).where(ChatSession.user_id == current_user.id)
    if project_id:
        query = query.where(ChatSession.project_id == project_id)
    
    result = await db.execute(query)
    sessions = result.scalars().all()
    return [{
        "id": s.id,
        "title": s.title,
        "project_id": s.project_id,
        "is_pinned": s.is_pinned,
        "folder": s.folder,
        "created_at": s.created_at
    } for s in sessions]

@router.post("")
async def create_session(
    payload: SessionIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = str(uuid.uuid4())
    new_session = ChatSession(
        id=session_id,
        user_id=current_user.id,
        project_id=payload.project_id,
        title=payload.title,
        folder=payload.folder
    )
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    return {"status": "success", "session_id": session_id, "title": new_session.title}

@router.get("/{session_id}/messages")
async def get_messages(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Verify session belongs to user
    s_res = await db.execute(select(ChatSession).where(ChatSession.id == session_id, ChatSession.user_id == current_user.id))
    session = s_res.scalars().first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")
        
    m_res = await db.execute(
        select(ChatMessage).where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.asc())
    )
    messages = m_res.scalars().all()
    return [{"role": m.role, "content": m.content, "created_at": m.created_at} for m in messages]

@router.post("/{session_id}/messages")
async def send_message(
    session_id: str,
    payload: MessageIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. Verify session
    s_res = await db.execute(select(ChatSession).where(ChatSession.id == session_id, ChatSession.user_id == current_user.id))
    session = s_res.scalars().first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")
        
    # Save User message
    user_msg = ChatMessage(session_id=session_id, role="user", content=payload.content)
    db.add(user_msg)
    await db.commit()
    
    # 2. Get active configurations & keys
    us_data = await get_active_settings(current_user.id, db)
    
    # 3. Retrieve past messages for history context (limit to last 10 messages)
    m_res = await db.execute(
        select(ChatMessage).where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.desc()).limit(11)
    )
    past_messages = list(reversed(m_res.scalars().all()))[:-1] # Exclude the user_msg we just added
    
    # 4. Perform RAG query if active
    retrieved_context = ""
    sources = []
    if payload.use_rag:
        try:
            vs = ChromaStore()
            eg = EmbeddingGenerator()
            re = RetrievalEngine(vs, eg)
            rag_result = re.retrieve(payload.content, limit=5)
            if rag_result:
                retrieved_context = "\n\n".join(
                    f"Source: {r.get('metadata', {}).get('source_file', 'Unknown')}\nContext: {r.get('text', '')}"
                    for r in rag_result
                )
                sources = list(set(r.get('metadata', {}).get('source_file') for r in rag_result if r.get('metadata', {}).get('source_file')))
        except Exception as e:
            logger.warning(f"RAG Retrieval failed during chat execution: {str(e)}")
            
    # Compile prompt
    system_prompt = us_data["system_instruction"]
    if retrieved_context:
        system_prompt += f"\n\nUse the following verified context from the UPSC library to answer. If the context is not sufficient, fall back to your general knowledge but prioritize these facts and cite the source file in your explanations:\n{retrieved_context}"
        
    async def chat_streamer():
        client = httpx.AsyncClient()
        full_response = []
        
        try:
            # Route to provider
            if us_data["provider"] == "openai" and us_data["openai_key"]:
                headers = {
                    "Authorization": f"Bearer {us_data['openai_key']}",
                    "Content-Type": "application/json"
                }
                messages_payload = [{"role": "system", "content": system_prompt}]
                for pm in past_messages:
                    messages_payload.append({"role": pm.role, "content": pm.content})
                messages_payload.append({"role": "user", "content": payload.content})
                
                req_data = {
                    "model": us_data["model"] or "gpt-4o",
                    "messages": messages_payload,
                    "stream": True
                }
                
                async with client.stream("POST", "https://api.openai.com/v1/chat/completions", headers=headers, json=req_data, timeout=30.0) as r:
                    if r.status_code != 200:
                        yield f"Error: OpenAI returned status {r.status_code}"
                        return
                    async for line in r.iter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:].strip()
                            if data_str == "[DONE]":
                                break
                            try:
                                chunk = json.loads(data_str)
                                text = chunk["choices"][0]["delta"].get("content", "")
                                if text:
                                    full_response.append(text)
                                    yield text
                            except Exception:
                                pass
                                
            elif us_data["provider"] == "gemini" and us_data["gemini_key"]:
                # Call Gemini API
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{us_data['model'] or 'gemini-1.5-flash'}:streamGenerateContent?key={us_data['gemini_key']}"
                contents = []
                for pm in past_messages:
                    role = "user" if pm.role == "user" else "model"
                    contents.append({"role": role, "parts": [{"text": pm.content}]})
                # Add current prompt
                contents.append({"role": "user", "parts": [{"text": f"{system_prompt}\n\nUser Question: {payload.content}"}]})
                
                req_data = {
                    "contents": contents
                }
                async with client.stream("POST", url, json=req_data, timeout=30.0) as r:
                    if r.status_code != 200:
                        yield f"Error: Gemini returned status {r.status_code}"
                        return
                    # Gemini returns streamed JSON array elements
                    buffer = ""
                    async for chunk in r.iter_raw():
                        buffer += chunk.decode("utf-8")
                        # Basic parsing of Gemini stream JSON
                        # In real deployment, streamGenerateContent yields server-sent events or raw json chunks
                        try:
                            # Try parsing buffer as direct JSON chunks
                            clean_buf = buffer.strip()
                            if clean_buf.startswith("["): clean_buf = clean_buf[1:]
                            if clean_buf.endswith("]"): clean_buf = clean_buf[:-1]
                            
                            # Split on parts
                            parts = clean_buf.split(',\n')
                            for p in parts:
                                js = json.loads(p.strip())
                                text = js["candidates"][0]["content"]["parts"][0]["text"]
                                if text:
                                    full_response.append(text)
                                    yield text
                            buffer = ""
                        except Exception:
                            pass
                            
            elif us_data["provider"] == "claude" and us_data["claude_key"]:
                headers = {
                    "x-api-key": us_data["claude_key"],
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                }
                messages_payload = []
                for pm in past_messages:
                    messages_payload.append({"role": pm.role, "content": pm.content})
                messages_payload.append({"role": "user", "content": payload.content})
                
                req_data = {
                    "model": us_data["model"] or "claude-3-5-sonnet-20241022",
                    "system": system_prompt,
                    "messages": messages_payload,
                    "max_tokens": 4000,
                    "stream": True
                }
                async with client.stream("POST", "https://api.anthropic.com/v1/messages", headers=headers, json=req_data, timeout=30.0) as r:
                    if r.status_code != 200:
                        yield f"Error: Anthropic returned status {r.status_code}"
                        return
                    async for line in r.iter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:].strip()
                            try:
                                chunk = json.loads(data_str)
                                if chunk.get("type") == "content_block_delta":
                                    text = chunk["delta"].get("text", "")
                                    if text:
                                        full_response.append(text)
                                        yield text
                            except Exception:
                                pass
            else:
                # Local/Fallback mock generator
                # Generates a rich simulated response citing the sources if RAG is used
                simulated = (
                    f"### Conceptual Analysis of: {payload.content[:50]}...\n\n"
                    f"This analysis is aligned with civil services standard preparation parameters. "
                )
                if sources:
                    simulated += f"Using source data from **{sources[0]}**:\n\n"
                    simulated += f"1. **Core Concept:** The issue involves key constitutional provisions and government circulars.\n"
                    simulated += f"2. **Implications:** It affects policy enforcement and administrative execution at national levels.\n\n"
                    simulated += f"*Note: This response was simulated locally using mock fallback logic.*"
                else:
                    simulated += f"\n\n1. **Topic Overview:** Standard UPSC syllabus details regarding the question.\n"
                    simulated += f"2. **Critical Highlights:** Detail 1, Detail 2.\n"
                    simulated += f"3. **Conclusion:** General standard way-forward recommendations."
                
                for word in simulated.split(" "):
                    yield word + " "
                    await asyncio.sleep(0.05)
                    full_response.append(word + " ")
                    
        except Exception as e:
            yield f"\n[Stream Exception: {str(e)}]"
        finally:
            await client.aclose()
            # Save Assistant Response
            final_text = "".join(full_response).strip()
            if final_text:
                async with AsyncSessionLocal() as session:
                    assistant_msg = ChatMessage(session_id=session_id, role="assistant", content=final_text)
                    session.add(assistant_msg)
                    await session.commit()

    # Get AsyncSessionLocal for saving in background thread
    from backend.database.connection import AsyncSessionLocal

    return StreamingResponse(chat_streamer(), media_type="text/plain")
