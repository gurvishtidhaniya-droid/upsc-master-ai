from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from backend.database.connection import get_db
from backend.database.models import User, Prompt
from backend.authentication.auth import get_current_user

router = APIRouter(prefix="/prompts", tags=["Prompt Library"])

class PromptIn(BaseModel):
    title: str
    content: str
    category: Optional[str] = "General"

@router.get("")
async def list_prompts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Prompt).where(Prompt.user_id == current_user.id))
    prompts = result.scalars().all()
    return [{"id": p.id, "title": p.title, "content": p.content, "category": p.category} for p in prompts]

@router.post("")
async def save_prompt(
    payload: PromptIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    new_prompt = Prompt(
        user_id=current_user.id,
        title=payload.title,
        content=payload.content,
        category=payload.category
    )
    db.add(new_prompt)
    await db.commit()
    await db.refresh(new_prompt)
    return {"status": "success", "prompt": {"id": new_prompt.id, "title": new_prompt.title}}

@router.delete("/{prompt_id}")
async def delete_prompt(
    prompt_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Prompt).where(Prompt.user_id == current_user.id, Prompt.id == prompt_id)
    )
    prompt = result.scalars().first()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found.")
        
    await db.delete(prompt)
    await db.commit()
    return {"status": "success", "message": "Prompt deleted successfully"}
