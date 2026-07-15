from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional

from backend.authentication.auth import get_current_user
from backend.database.models import User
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

class TranslateIn(BaseModel):
    text: str
    target_lang: str

@router.post("/book")
async def generate_chapter(
    payload: BookGenIn,
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="Forbidden: Aspirants cannot generate book chapters.")
    return ContentGeneratorService.generate_book_chapter(
        payload.chapter_title, payload.exam, payload.context
    )

@router.post("/mcq")
async def generate_mcqs(
    payload: MCQGenIn,
    current_user: User = Depends(get_current_user)
):
    return ContentGeneratorService.generate_mcq(
        payload.topic, payload.exam, payload.count
    )

@router.post("/mains")
async def generate_mains(
    payload: MainsGenIn,
    current_user: User = Depends(get_current_user)
):
    return ContentGeneratorService.generate_mains_answer(
        payload.question, payload.exam, payload.context
    )

@router.post("/translate")
async def translate(
    payload: TranslateIn,
    current_user: User = Depends(get_current_user)
):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    return ContentGeneratorService.translate_content(
        payload.text, payload.target_lang
    )
