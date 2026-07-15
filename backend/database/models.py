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
