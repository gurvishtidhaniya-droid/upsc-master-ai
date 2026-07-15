from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from backend.database.connection import get_db
from backend.database.models import User, UserSettings
from backend.authentication.auth import get_current_user

router = APIRouter(prefix="/settings", tags=["User Settings"])

class SettingsUpdate(BaseModel):
    active_provider: str  # local, openai, gemini, claude
    active_model: str
    openai_key: Optional[str] = ""
    gemini_key: Optional[str] = ""
    claude_key: Optional[str] = ""
    system_instruction: Optional[str] = ""

@router.get("")
async def get_settings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(UserSettings).where(UserSettings.user_id == current_user.id))
    user_settings = result.scalars().first()
    
    if not user_settings:
        user_settings = UserSettings(user_id=current_user.id)
        db.add(user_settings)
        await db.commit()
        await db.refresh(user_settings)
        
    return {
        "active_provider": user_settings.active_provider,
        "active_model": user_settings.active_model,
        "openai_key": user_settings.openai_key or "",
        "gemini_key": user_settings.gemini_key or "",
        "claude_key": user_settings.claude_key or "",
        "system_instruction": user_settings.system_instruction or ""
    }

@router.post("")
async def update_settings(
    payload: SettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(UserSettings).where(UserSettings.user_id == current_user.id))
    user_settings = result.scalars().first()
    
    if not user_settings:
        user_settings = UserSettings(user_id=current_user.id)
        db.add(user_settings)
        
    user_settings.active_provider = payload.active_provider
    user_settings.active_model = payload.active_model
    user_settings.openai_key = payload.openai_key
    user_settings.gemini_key = payload.gemini_key
    user_settings.claude_key = payload.claude_key
    user_settings.system_instruction = payload.system_instruction
    
    await db.commit()
    return {"status": "success", "message": "Settings updated successfully"}
