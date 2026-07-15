import os
import httpx
import json
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List

from settings import logger
from backend.database.models import UserSettings
from backend.rag.orchestrator import RAGOrchestrator
from backend.vector_database.chroma_store import ChromaStore
from backend.embeddings.generator import EmbeddingGenerator
from backend.retrieval.engine import RetrievalEngine

class ContentGeneratorService:
    """
    Service class managing generation requests for books, notes, MCQs,
    Mains answers, and translations using the user's active LLM configuration and RAG context.
    """

    @staticmethod
    async def get_user_llm_config(user_id: int, db: AsyncSession) -> Dict[str, Any]:
        result = await db.execute(select(UserSettings).where(UserSettings.user_id == user_id))
        us = result.scalars().first()
        
        provider = "local"
        model = "mock-model"
        openai_key = os.getenv("OPENAI_API_KEY")
        gemini_key = os.getenv("GEMINI_API_KEY")
        claude_key = os.getenv("CLAUDE_API_KEY")
        system_instruction = "You are UPSC Master, a premium academic assistant for civil services preparation."
        
        if us:
            if us.active_provider: provider = us.active_provider
            if us.active_model: model = us.active_model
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

    @staticmethod
    async def get_rag_context(query: str) -> str:
        try:
            vs = ChromaStore()
            eg = EmbeddingGenerator()
            re = RetrievalEngine(vs, eg)
            rag_result = re.retrieve(query, limit=5)
            if rag_result:
                return "\n\n".join(
                    f"Source: {r.get('metadata', {}).get('source_file', 'Unknown')}\nContext: {r.get('text', '')}"
                    for r in rag_result
                )
        except Exception as e:
            logger.warning(f"RAG context retrieval failed during generation: {str(e)}")
        return ""

    @staticmethod
    async def query_llm(system_prompt: str, user_prompt: str, user_id: int, db: AsyncSession) -> str:
        config = await ContentGeneratorService.get_user_llm_config(user_id, db)
        
        provider = config["provider"]
        model = config["model"]
        
        try:
            async with httpx.AsyncClient() as client:
                if provider == "openai" and config["openai_key"]:
                    headers = {
                        "Authorization": f"Bearer {config['openai_key']}",
                        "Content-Type": "application/json"
                    }
                    payload = {
                        "model": model or "gpt-4o",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        "temperature": 0.3
                    }
                    res = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=45.0)
                    if res.status_code == 200:
                        return res.json()["choices"][0]["message"]["content"]
                    else:
                        logger.error(f"OpenAI API returned error status {res.status_code}: {res.text}")
                        
                elif provider == "gemini" and config["gemini_key"]:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model or 'gemini-1.5-flash'}:generateContent?key={config['gemini_key']}"
                    payload = {
                        "contents": [{
                            "parts": [{"text": f"{system_prompt}\n\nTask:\n{user_prompt}"}]
                        }]
                    }
                    res = await client.post(url, json=payload, timeout=45.0)
                    if res.status_code == 200:
                        return res.json()["candidates"][0]["content"]["parts"][0]["text"]
                    else:
                        logger.error(f"Gemini API returned error status {res.status_code}: {res.text}")
                        
                elif provider == "claude" and config["claude_key"]:
                    headers = {
                        "x-api-key": config["claude_key"],
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json"
                    }
                    payload = {
                        "model": model or "claude-3-5-sonnet-20241022",
                        "system": system_prompt,
                        "messages": [{"role": "user", "content": user_prompt}],
                        "max_tokens": 4000
                    }
                    res = await client.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload, timeout=45.0)
                    if res.status_code == 200:
                        return res.json()["content"][0]["text"]
                    else:
                        logger.error(f"Claude API returned error status {res.status_code}: {res.text}")
                        
        except Exception as e:
            logger.error(f"Failed to fetch content from LLM provider {provider}: {str(e)}")
            
        # Fallback simulated response
        return f"[Simulated Response] {user_prompt}\n\n(No active LLM API keys provided or API connection failed. Fallback details populated.)"

    @staticmethod
    async def generate_book_chapter(chapter_title: str, exam: str, context: str, user_id: int, db: AsyncSession) -> dict:
        logger.info(f"Generating book chapter: {chapter_title} for {exam}")
        
        # 1. Fetch context
        rag_context = await ContentGeneratorService.get_rag_context(chapter_title)
        
        system_prompt = (
            "You are a Senior UPSC faculty member and book writer. Write an extensive, coaching-quality book chapter "
            "conforming strictly to BOOK_RULES. Cover syllabus mapping, historical context, constitutional articles, "
            "critical committees (e.g. 2nd ARC, Punchhi, Sarkaria), and visual schematic recommendations (e.g. Mermaid syntax flowcharts)."
        )
        
        user_prompt = (
            f"Write a comprehensive UPSC book chapter on the topic: '{chapter_title}'.\n"
            f"Target Exam: {exam}\n"
            f"User context inputs: {context}\n"
            f"Referenced Library Source Material:\n{rag_context}"
        )
        
        generated = await ContentGeneratorService.query_llm(system_prompt, user_prompt, user_id, db)
        
        return {
            "title": chapter_title,
            "exam": exam,
            "generated_content": generated,
            "status": "draft"
        }

    @staticmethod
    async def generate_mcq(topic: str, exam: str, count: int, user_id: int, db: AsyncSession) -> dict:
        logger.info(f"Generating {count} MCQs on {topic} for {exam}")
        
        rag_context = await ContentGeneratorService.get_rag_context(topic)
        
        system_prompt = (
            "You are a Senior UPSC Prelims Question Setter. Generate Statement-based, Assertion-Reason, and List-Matching "
            "questions conforming strictly to UPSC Prelims standards. Provide options, correct keys, and extremely detailed explanations."
        )
        
        user_prompt = (
            f"Generate {count} UPSC standard Prelims practice questions on: '{topic}'.\n"
            f"Target Syllabus/Exam: {exam}\n"
            f"Referenced Library Source Material:\n{rag_context}"
        )
        
        generated = await ContentGeneratorService.query_llm(system_prompt, user_prompt, user_id, db)
        
        return {
            "topic": topic,
            "exam": exam,
            "mcqs": generated
        }

    @staticmethod
    async def generate_mains_answer(question: str, exam: str, context: str, user_id: int, db: AsyncSession) -> dict:
        logger.info(f"Generating Mains answer for: '{question}'")
        
        rag_context = await ContentGeneratorService.get_rag_context(question)
        
        system_prompt = (
            "You are a Senior UPSC Mains Examiner. Draft a publication-quality model answer with "
            "Introduction (defining core terms/links to constitution), Body (subheadings, data points, tables, diagrams), "
            "Way Forward (citing ARC recommendations), and Conclusion (SDGs/constitutional alignment)."
        )
        
        user_prompt = (
            f"Draft a model answer for the Mains question: '{question}'\n"
            f"Target Exam: {exam}\n"
            f"User context inputs: {context}\n"
            f"Referenced Library Source Material:\n{rag_context}"
        )
        
        generated = await ContentGeneratorService.query_llm(system_prompt, user_prompt, user_id, db)
        
        return {
            "question": question,
            "answer": generated
        }

    @staticmethod
    async def generate_notes(topic: str, exam: str, notes_type: str, context: str, user_id: int, db: AsyncSession) -> dict:
        logger.info(f"Generating {notes_type} notes on: '{topic}'")
        
        rag_context = await ContentGeneratorService.get_rag_context(topic)
        
        system_prompt = (
            f"You are a UPSC educator. Generate premium {notes_type} study notes on the given topic. "
            "Structure it cleanly with bullet points, value-add tables, and bold key terms. "
            "If 'Bilingual' is requested, output key technical terms in both English and Hindi."
        )
        
        user_prompt = (
            f"Create {notes_type} notes on the topic: '{topic}'\n"
            f"Target Exam Relevance: {exam}\n"
            f"User context inputs: {context}\n"
            f"Referenced Library Source Material:\n{rag_context}"
        )
        
        generated = await ContentGeneratorService.query_llm(system_prompt, user_prompt, user_id, db)
        
        return {
            "topic": topic,
            "exam": exam,
            "notes_type": notes_type,
            "generated_content": generated
        }

    @staticmethod
    async def translate_content(text: str, target_lang: str, user_id: int, db: AsyncSession) -> dict:
        logger.info(f"Translating text to: {target_lang}")
        
        system_prompt = (
            f"You are an academic translator. Translate the source English UPSC study material into accurate, "
            f"academic-level {target_lang}. Keep technical terms clear and readable."
        )
        
        user_prompt = f"Translate the following text into {target_lang}:\n\n{text}"
        
        translated = await ContentGeneratorService.query_llm(system_prompt, user_prompt, user_id, db)
        
        return {
            "original_text": text,
            "target_language": target_lang,
            "translated_text": translated
        }
