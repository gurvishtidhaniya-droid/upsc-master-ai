import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "UPSC & State PCS Master AI Platform"
    API_VERSION: str = "v1"
    
    # Database Configurations
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./upsc_db.db")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Vector DB Configurations
    CHROMA_DB_PATH: str = os.getenv("CHROMA_DB_PATH", "d:/upsc master project/VECTOR_DATABASE")
    CHROMA_COLLECTION_NAME: str = "upsc_master_collection"
    
    # External API Integrations (Defaults/Mocks)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    CLAUDE_API_KEY: str = os.getenv("CLAUDE_API_KEY", "")
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    
    # Embedding Configuration
    EMBEDDING_PROVIDER: str = os.getenv("EMBEDDING_PROVIDER", "local")  # local, openai, gemini
    EMBEDDING_MODEL_NAME: str = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
    
    # Tesseract OCR Paths
    TESSERACT_CMD_PATH: str = os.getenv("TESSERACT_CMD_PATH", r"C:\Program Files\Tesseract-OCR\tesseract.exe" if os.name == 'nt' else "/usr/bin/tesseract")
    
    # Security Configurations
    SECRET_KEY: str = os.getenv("SECRET_KEY", "SUPER_SECRET_UPSC_MASTER_TOKEN_OS_KEY_2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    class Config:
        case_sensitive = True

settings = Settings()
