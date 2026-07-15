from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
from settings import logger

from backend.authentication.router import router as auth_router
from backend.rag.router import router as rag_router
from backend.generation.router import router as gen_router
from backend.settings_router import router as settings_router
from backend.project_router import router as project_router
from backend.prompt_router import router as prompt_router
from backend.chat_router import router as chat_router

# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Commercial-grade AI platform for UPSC and State PCS exam preparation and content generation.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Set CORS policy standards
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(rag_router, prefix="/api/v1")
app.include_router(gen_router, prefix="/api/v1")
app.include_router(settings_router, prefix="/api/v1")
app.include_router(project_router, prefix="/api/v1")
app.include_router(prompt_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")

# Lifespan and Startup Event Configurations
@app.on_event("startup")
async def startup_event():
    logger.info("Starting up UPSC Master backend services...")
    logger.info(f"Database target URL: {settings.DATABASE_URL}")
    logger.info(f"Vector Store path: {settings.CHROMA_DB_PATH}")
    
    # Auto-initialize database schema
    logger.info("Ensuring database tables are initialized...")
    try:
        from backend.database.connection import engine, Base
        from backend.database.models import (
            User, DocumentMetadata, SyllabusTrack, 
            Project, Prompt, ChatSession, ChatMessage, 
            Download, UserSettings
        )
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database schema check complete. Tables verified/created successfully.")
    except Exception as e:
        logger.error(f"Database auto-initialization failed: {str(e)}", exc_info=True)

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down UPSC Master backend services...")

# Exception Handler for unexpected server failures
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error in API: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please consult logs or contact administrator."}
    )

# Root status check
@app.get("/")
async def root_status():
    return {
        "status": "online",
        "project": settings.PROJECT_NAME,
        "version": "1.0.0",
        "api_docs": "/docs"
    }

