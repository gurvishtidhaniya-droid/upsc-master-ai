from typing import Dict, Any
from settings import logger

class DocumentValidator:
    """
    Asserts schema compliance on the fully processed document JSON payload before saving.
    """

    @staticmethod
    def validate_processed_document(doc_json: Dict[str, Any]) -> bool:
        logger.info("Validating processed document JSON schema...")
        
        # Check required primary keys
        required_keys = ["raw_text", "tables", "metadata", "chunks"]
        for key in required_keys:
            if key not in doc_json:
                logger.error(f"Validation Failed: Missing required key '{key}' in document schema.")
                return False

        # Validate metadata subschema
        metadata = doc_json["metadata"]
        required_meta_keys = ["source_file", "file_name", "word_count", "gs_paper", "language"]
        for rkey in required_meta_keys:
            if rkey not in metadata:
                logger.error(f"Validation Failed: Metadata missing required key '{rkey}'.")
                return False

        # Validate chunk list structures
        chunks = doc_json["chunks"]
        if not isinstance(chunks, list):
            logger.error("Validation Failed: 'chunks' key must contain a list of chunks.")
            return False

        for idx, chunk in enumerate(chunks):
            if "text" not in chunk or "metadata" not in chunk:
                logger.error(f"Validation Failed: Chunk at index {idx} missing 'text' or 'metadata'.")
                return False
            
            chunk_meta = chunk["metadata"]
            if "heading_context" not in chunk_meta or "page" not in chunk_meta:
                logger.error(f"Validation Failed: Chunk metadata at index {idx} missing 'heading_context' or 'page'.")
                return False

        logger.info("Document validation passed. Schema conforms 100% to production standards.")
        return True
