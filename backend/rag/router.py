import os
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from backend.authentication.auth import get_current_user
from backend.database.models import User
from backend.rag.orchestrator import RAGOrchestrator

router = APIRouter(prefix="/rag", tags=["RAG & Document Ingestion"])
orchestrator = RAGOrchestrator()

class QueryIn(BaseModel):
    question: str
    filter_dict: Optional[Dict[str, Any]] = None

class IngestIn(BaseModel):
    file_path: str
    metadata: Optional[Dict[str, Any]] = None

class IngestDirIn(BaseModel):
    directory_path: str
    metadata: Optional[Dict[str, Any]] = None

@router.post("/query")
async def query_rag(
    payload: QueryIn, 
    current_user: User = Depends(get_current_user)
):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        result = orchestrator.query(payload.question, filter_dict=payload.filter_dict)
        return {
            "status": "success",
            "context_prompt": result["context_prompt"],
            "retrieved_sources": result["sources"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ingest")
async def ingest_document(
    payload: IngestIn,
    current_user: User = Depends(get_current_user)
):
    # Only admin/editors can ingest documents
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Insufficient privileges to ingest content."
        )
        
        # Resolve path separator for windows/linux mapping
        normalized_path = os.path.normpath(payload.file_path)
    success = orchestrator.ingest_document(payload.file_path, metadata=payload.metadata)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to ingest document. Check logs for details.")
        
    return {"status": "success", "message": f"Successfully indexed {payload.file_path}"}

@router.post("/ingest_directory")
async def ingest_directory(
    payload: IngestDirIn,
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Insufficient privileges to ingest content."
        )
    if not os.path.exists(payload.directory_path):
        raise HTTPException(status_code=400, detail="Provided directory path does not exist on disk.")
    try:
        # Run directory ingestion recursively
        orchestrator.ingest_directory(payload.directory_path, metadata=payload.metadata)
        return {"status": "success", "message": f"Successfully completed directory scan on {payload.directory_path}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sources")
async def get_indexed_sources(
    current_user: User = Depends(get_current_user)
):
    try:
        sources = orchestrator.vector_store.get_all_indexed_paths()
        return {"status": "success", "indexed_documents": sources, "count": len(sources)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
