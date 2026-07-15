import asyncio
import os
import sys

# Ensure parent path exists
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.database.connection import engine, Base
from backend.database.models import User, DocumentMetadata, SyllabusTrack
from settings import logger

async def initialize_database():
    logger.info("Connecting to PostgreSQL database and preparing schema...")
    try:
        async with engine.begin() as conn:
            # Create all tables defined in models.py
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database schema initialized successfully. All tables created.")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(initialize_database())
