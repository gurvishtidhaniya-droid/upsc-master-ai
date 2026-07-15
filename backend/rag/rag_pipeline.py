from typing import Dict, Any, Optional
from backend.embeddings.embedding_service import EmbeddingService
from backend.vector_database.chroma_manager import ChromaManager
from backend.indexing.document_indexer import DocumentIndexer
from backend.indexing.index_manager import IndexManager
from backend.retrieval.query_engine import QueryEngine
from settings import logger

class RAGPipeline:
    """
    Unified entry point for managing document indexing, duplicate detection,
    and grounded retrieval queries across the platform.
    """

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.chroma_manager = ChromaManager()
        self.indexer = DocumentIndexer(self.chroma_manager, self.embedding_service)
        self.index_manager = IndexManager()
        self.query_engine = QueryEngine(self.chroma_manager, self.embedding_service)

    async def ingest_file(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Extracts, chunks, embeds, and indexes a file. Automatically calculates
        file hashes to check for duplicate/unchanged items before indexing.
        """
        try:
            # 1. Compute hash
            f_hash = self.indexer.get_file_hash(file_path)
            
            # 2. Check if already indexed
            if self.index_manager.is_file_indexed(file_path, f_hash):
                logger.info(f"Skipping indexing: '{file_path}' is already indexed and unchanged.")
                return True

            self.index_manager.update_status(file_path, "indexing", f_hash)
            
            # 3. Trigger document indexing pipeline
            success = self.indexer.index_file(file_path, metadata=metadata)
            
            if success:
                self.index_manager.update_status(file_path, "indexed", f_hash)
                # Clear query cache on new index insertion
                self.query_engine.cache.clear()
                return True
            else:
                self.index_manager.update_status(file_path, "failed", f_hash, error_msg="Pipeline generation error")
                return False
                
        except Exception as e:
            logger.error(f"Failed to ingest file {file_path}: {str(e)}", exc_info=True)
            self.index_manager.update_status(file_path, "failed", "", error_msg=str(e))
            return False

    async def query(self, question: str, filter_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes search retrieval against the vector store and returns context and sources.
        """
        return self.query_engine.execute_query(question, filter_dict=filter_dict)
