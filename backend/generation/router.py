from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from backend.authentication.auth import get_current_user
from backend.database.models import User
from backend.database.connection import get_db
from backend.generation.services import ContentGeneratorService

router = APIRouter(prefix="/generate", tags=["Generative Content Engines"])

class BookGenIn(BaseModel):
    chapter_title: str
    exam: str
    context: Optional[str] = ""

class MCQGenIn(BaseModel):
    topic: str
    exam: str
    count: Optional[int] = 5

class MainsGenIn(BaseModel):
    question: str
    exam: str
    context: Optional[str] = ""

class NotesGenIn(BaseModel):
    topic: str
    exam: str
    notes_type: str  # Detailed, Short, Bilingual, Revision
    context: Optional[str] = ""

class TranslateIn(BaseModel):
    text: str
    target_lang: str

@router.post("/book")
async def generate_chapter(
    payload: BookGenIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="Forbidden: Aspirants cannot generate book chapters.")
    return await ContentGeneratorService.generate_book_chapter(
        payload.chapter_title, payload.exam, payload.context, current_user.id, db
    )

@router.post("/mcq")
async def generate_mcqs(
    payload: MCQGenIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await ContentGeneratorService.generate_mcq(
        payload.topic, payload.exam, payload.count, current_user.id, db
    )

@router.post("/mains")
async def generate_mains(
    payload: MainsGenIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await ContentGeneratorService.generate_mains_answer(
        payload.question, payload.exam, payload.context, current_user.id, db
    )

@router.post("/notes")
async def generate_notes(
    payload: NotesGenIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await ContentGeneratorService.generate_notes(
        payload.topic, payload.exam, payload.notes_type, payload.context, current_user.id, db
    )

@router.post("/translate")
async def translate(
    payload: TranslateIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    return await ContentGeneratorService.translate_content(
        payload.text, payload.target_lang, current_user.id, db
    )
