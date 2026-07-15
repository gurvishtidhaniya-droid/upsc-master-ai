from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, JSON, Text
from sqlalchemy.sql import func
from backend.database.connection import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    role = Column(String, default="aspirant")  # aspirant, admin, editor
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DocumentMetadata(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    path = Column(String, unique=True, nullable=False)
    extension = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, parsing, indexed, failed
    pages = Column(Integer, default=0)
    is_scanned = Column(Boolean, default=False)
    file_size_bytes = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class SyllabusTrack(Base):
    __tablename__ = "syllabus_tracker"
    
    id = Column(Integer, primary_key=True, index=True)
    exam = Column(String, nullable=False)
    paper = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    status = Column(String, default="not_started")  # not_started, in_progress, completed
    revision_count = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Prompt(Base):
    __tablename__ = "prompts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String, default="General")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(String, primary_key=True, index=True)  # UUID string
    user_id = Column(Integer, index=True, nullable=False)
    project_id = Column(Integer, index=True, nullable=True)
    title = Column(String, nullable=False)
    is_pinned = Column(Boolean, default=False)
    folder = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True, nullable=False)
    role = Column(String, nullable=False)  # user, assistant
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Download(Base):
    __tablename__ = "downloads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    title = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, docx, html, md
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class UserSettings(Base):
    __tablename__ = "user_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, index=True, nullable=False)
    active_provider = Column(String, default="local")  # local, openai, gemini, claude
    active_model = Column(String, default="mock-model")
    openai_key = Column(String, nullable=True)
    gemini_key = Column(String, nullable=True)
    claude_key = Column(String, nullable=True)
    system_instruction = Column(Text, nullable=True)

