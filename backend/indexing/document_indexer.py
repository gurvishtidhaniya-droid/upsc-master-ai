import os
import hashlib
from typing import Dict, Any
from settings import logger
from backend.loaders.document_loader import DocumentLoader
from backend.embeddings.embedding_service import EmbeddingService
from backend.vector_database.chroma_manager import ChromaManager

class DocumentIndexer:
    """
    Manages document chunking, duplicate detection (via hash comparison),
    and bulk vector database indexing.
    """

    def __init__(self, chroma_manager: ChromaManager, embedding_service: EmbeddingService):
        self.loader = DocumentLoader()
        self.chroma_manager = chroma_manager
        self.embedding_service = embedding_service

    def index_file(self, file_path: str, metadata: Dict[str, Any] = None) -> bool:
        if not os.path.exists(file_path):
            logger.error(f"Cannot index non-existent file: {file_path}")
            return False

        logger.info(f"Indexing document: {file_path}")
        try:
            # 1. Run loader parsing and chunking
            # Generates a clean JSON file in the cache directory containing metadata and semantic chunks
            processed_json_path = self.loader.load_and_process(file_path)
            
            import json
            with open(processed_json_path, 'r', encoding='utf-8') as f:
                payload = json.load(f)

            chunks = payload["chunks"]
            if not chunks:
                logger.warning(f"Document has no extractable semantic chunks: {file_path}")
                return False

            # 2. Extract texts and metadata payloads
            texts = [c["text"] for c in chunks]
            metadatas = [c["metadata"] for c in chunks]
            
            if metadata:
                for m in metadatas:
                    m.update(metadata)

            # 3. Generate vectors in batch
            logger.info(f"Generating vectors for {len(texts)} chunks...")
            embeddings = self.embedding_service.get_embeddings_batch(texts)

            # 4. Insert into ChromaDB collection
            self.chroma_manager.insert(texts, embeddings, metadatas)
            logger.info(f"Successfully loaded and indexed: {os.path.basename(file_path)}")
            return True

        except Exception as e:
            logger.error(f"Error during incremental indexing pipeline for {file_path}: {str(e)}", exc_info=True)
            return False

    @staticmethod
    def get_file_hash(file_path: str) -> str:
        # Calculate SHA256 of file to assert exact duplicate checks
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()
