import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any

# Ensure correct path resolution
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from RAG_ENGINE.rag_orchestrator import RAGOrchestrator

app = FastAPI(
    title="UPSC Master Production RAG API",
    description="FastAPI service for semantic document search, context retrieval, and citation verification.",
    version="1.0.0"
)

# Instantiate orchestrator on startup
print("[FastAPI Startup] Initializing RAG Orchestrator...")
orchestrator = RAGOrchestrator()

class IngestRequest(BaseModel):
    directory_path: str
    syllabus_mapping: Optional[Dict[str, Any]] = None

class QueryRequest(BaseModel):
    question: str
    filter_dict: Optional[Dict[str, Any]] = None

@app.post("/ingest", summary="Ingest documents from directory")
def ingest_directory(request: IngestRequest):
    if not os.path.exists(request.directory_path):
        raise HTTPException(status_code=400, detail="Provided directory path does not exist on disk.")
        
    try:
        orchestrator.ingest_directory(request.directory_path, syllabus_mapping=request.syllabus_mapping)
        return {"status": "success", "message": f"Successfully indexed new files in {request.directory_path}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", summary="Query the vector database for structured context")
def query_database(request: QueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Query question cannot be empty.")
        
    try:
        context_data = orchestrator.query_context(request.question, filter_dict=request.filter_dict)
        return {
            "status": "success",
            "system_context": context_data["system_context"],
            "retrieved_sources": context_data["sources"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sources", summary="Retrieve a list of all indexed documents")
def get_indexed_sources():
    try:
        sources = orchestrator.vector_store.get_all_document_sources()
        return {"status": "success", "indexed_documents": sources, "count": len(sources)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health", summary="Service health check")
def health_check():
    return {"status": "healthy", "database_path": orchestrator.vector_store.db_path}

if __name__ == "__main__":
    import uvicorn
    # Start the dev server on port 8000
    uvicorn.run(app, host="127.0.0.1", port=8000)
