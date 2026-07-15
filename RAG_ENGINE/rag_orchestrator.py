import os
import sys

# Ensure parent directories are on path to allow clean imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from INGESTION.document_parser import DocumentParser
from INGESTION.semantic_chunker import SemanticChunker
from RAG_ENGINE.embedding_generator import EmbeddingGenerator
from RAG_ENGINE.vector_store import VectorStore
from RAG_ENGINE.retrieval_and_rerank import RetrievalAndRerank
from RAG_ENGINE.context_and_citation import ContextAndCitation

class RAGOrchestrator:
    """
    Orchestrates the entire RAG pipeline (Ingestion, Chunking, Embeddings,
    Vector database storage, retrieval, re-ranking, and context building).
    """

    def __init__(self, db_path="d:/upsc master project/VECTOR_DATABASE", provider="local"):
        self.parser = DocumentParser()
        self.chunker = SemanticChunker()
        self.embedding_gen = EmbeddingGenerator(provider=provider)
        self.vector_store = VectorStore(db_path=db_path)
        self.retrieval_engine = RetrievalAndRerank(self.vector_store, self.embedding_gen)
        self.context_engine = ContextAndCitation()

    def ingest_directory(self, dir_path, syllabus_mapping=None):
        """
        Scans a directory, parses files, splits them semantically,
        generates embeddings, and indexes them in ChromaDB.
        """
        if not os.path.exists(dir_path):
            print(f"[Ingestion Error] Directory does not exist: {dir_path}")
            return
            
        print(f"[Ingestion] Scanning directory: {dir_path}...")
        supported_exts = ['.pdf', '.docx', '.pptx', '.txt', '.md', '.markdown', '.csv', '.xlsx']
        
        # Get list of already indexed files to prevent double-processing
        already_indexed = self.vector_store.get_all_document_sources()
        
        for root, _, files in os.walk(dir_path):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in supported_exts:
                    full_path = os.path.join(root, file)
                    
                    if full_path in already_indexed:
                        # Skip if already processed
                        continue
                        
                    print(f"\n[Ingestion] Processing file: {file}...")
                    try:
                        # 1. Parse document
                        parsed_data = self.parser.parse(full_path)
                        
                        # 2. Setup source metadata
                        meta = {
                            "source_file": full_path,
                            "file_name": file,
                            "is_scanned": parsed_data["metadata"].get("is_scanned", False),
                            "document_version": 1.0
                        }
                        if syllabus_mapping:
                            meta.update(syllabus_mapping)
                            
                        # Combine text and table data for semantic chunking
                        full_content = parsed_data["text"]
                        if parsed_data["tables"]:
                            full_content += "\n\n### Extracted Tables:\n" + parsed_data["tables"]

                        # 3. Chunk text semantically
                        chunks = self.chunker.split_text(full_content, source_metadata=meta)
                        
                        if not chunks:
                            continue
                            
                        # 4. Generate embeddings in batch
                        chunk_texts = [c["text"] for c in chunks]
                        chunk_metas = [c["metadata"] for c in chunks]
                        
                        # Assign page numbers dynamically if possible (mock parsing pages)
                        for idx, cm in enumerate(chunk_metas):
                            cm["page"] = (idx // 2) + 1  # Approximate 2 chunks per page
                        
                        print(f"[Ingestion] Generating embeddings for {len(chunk_texts)} chunks...")
                        embeddings = self.embedding_gen.get_embeddings_batch(chunk_texts)
                        
                        # 5. Store in vector database
                        self.vector_store.add_chunks(chunk_texts, embeddings, chunk_metas)
                        print(f"[Ingestion] Document '{file}' indexed successfully.")
                        
                    except Exception as e:
                        print(f"[Ingestion Error] Failed to index {file}: {str(e)}")

    def query_context(self, question, filter_dict=None):
        """
        Retrieves the top 8 relevant context chunks, prioritizes them,
        and generates the final system prompt with citations.
        """
        # Retrieve and Rerank
        hits = self.retrieval_engine.retrieve(question, n_results=20, n_final=8, filter_dict=filter_dict)
        
        if not hits:
            return {
                "system_context": "No relevant context found in database.",
                "sources": []
            }
            
        # Build prompt context
        system_context = self.context_engine.build_context(hits)
        
        # Compile sources list
        sources = []
        for h in hits:
            meta = h.get("metadata", {})
            sources.append({
                "file": meta.get("source_file"),
                "page": meta.get("page"),
                "similarity": h.get("similarity"),
                "rerank_score": h.get("rerank_score")
            })
            
        return {
            "system_context": system_context,
            "sources": sources
        }

if __name__ == "__main__":
    # Test harness
    print("[RAG OS] Starting test harness...")
    orchestrator = RAGOrchestrator()
    
    # Check if KNOWLEDGE_LIBRARY has files to ingest
    library_path = "d:/upsc master project/KNOWLEDGE_LIBRARY"
    if os.path.exists(library_path):
        orchestrator.ingest_directory(library_path)
        
    print("[RAG OS] Test harness complete. Ready for search queries.")
