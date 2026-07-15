import uvicorn
from settings import logger

if __name__ == "__main__":
    logger.info("Initializing UPSC Master AI Platform Development Server...")
    # Start the development server
    uvicorn.run(
        "backend.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
