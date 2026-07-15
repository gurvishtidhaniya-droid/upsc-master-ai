import os
import sys
import time
from typing import Dict

# Add root folder to sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from backend.rag.orchestrator import RAGOrchestrator
from settings import logger

# Directories to exclude from scanning
BLACKLIST_DIRS = {
    ".git", "__pycache__", "tests", "VECTOR_DATABASE", "backend",
    "node_modules", "venv", ".venv", ".gemini", ".agents"
}

# File extensions to monitor
SUPPORTED_EXTS = {".pdf", ".docx", ".pptx", ".txt", ".md", ".markdown", ".csv", ".xlsx"}

def watch_workspace(workspace_dir: str, interval_seconds: int = 5):
    logger.info(f"[Watcher] Starting watch mode on: {workspace_dir}")
    logger.info(f"[Watcher] Excluded directories: {BLACKLIST_DIRS}")
    logger.info(f"[Watcher] Supported extensions: {SUPPORTED_EXTS}")
    
    orchestrator = RAGOrchestrator()
    mtime_cache: Dict[str, float] = {}
    
    logger.info("[Watcher] Synchronizing and checking existing files...")
    
    while True:
        try:
            for root, dirs, files in os.walk(workspace_dir):
                # Exclude blacklisted folders in-place
                dirs[:] = [d for d in dirs if d not in BLACKLIST_DIRS]
                
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in SUPPORTED_EXTS:
                        file_path = os.path.join(root, file)
                        try:
                            mtime = os.path.getmtime(file_path)
                        except OSError:
                            continue
                            
                        # If file is new or modified, run ingestion
                        if file_path not in mtime_cache or mtime_cache[file_path] != mtime:
                            mtime_cache[file_path] = mtime
                            logger.info(f"[Watcher] Change detected: {file_path}")
                            
                            # Ingest the document
                            success = orchestrator.ingest_document(file_path)
                            if success:
                                logger.info(f"[Watcher] Successfully synchronized: {file_path}")
                            else:
                                logger.warning(f"[Watcher] Failed to index: {file_path}")
                                
            time.sleep(interval_seconds)
        except KeyboardInterrupt:
            logger.info("[Watcher] Stopping watch mode...")
            break
        except Exception as e:
            logger.error(f"[Watcher Error] Exception occurred: {str(e)}", exc_info=True)
            time.sleep(interval_seconds)

if __name__ == "__main__":
    workspace = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
    watch_workspace(workspace)
