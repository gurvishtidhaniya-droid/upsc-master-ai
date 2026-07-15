from typing import Dict, Any, Optional
from backend.embeddings.embedding_service import EmbeddingService
from backend.vector_database.chroma_manager import ChromaManager
from backend.vector_database.vector_cache import VectorCache
from backend.retrieval.hybrid_search import HybridSearch
from backend.reranker.reranker import Reranker
from backend.retrieval.context_builder import ContextBuilder
from settings import logger

class QueryEngine:
    """
    Executes context retrieval requests. Checks the local cache,
    runs hybrid searches, executes semantic reranking, and formats the output context.
    """

    def __init__(self, chroma_manager: ChromaManager, embedding_service: EmbeddingService):
        self.chroma_manager = chroma_manager
        self.embedding_service = embedding_service
        self.cache = VectorCache()
        self.hybrid_search = HybridSearch(chroma_manager)
        self.reranker = Reranker()

    def execute_query(self, question: str, filter_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        logger.info(f"Processing RAG Query: '{question}'")
        
        # 1. Check local cache
        cached_context = self.cache.get(question, filter_dict)
        if cached_context:
            logger.info("Found matching query context in cache.")
            return ContextBuilder.build(cached_context)

        # 2. Generate Query Embedding
        query_vector = self.embedding_service.get_embedding(question)

        # 3. Hybrid search (Dense + Sparse retrieval) to extract Top 20 Candidates
        candidates = self.hybrid_search.search(question, query_vector, n_results=20, filter_dict=filter_dict)
        
        if not candidates:
            return {
                "context_prompt": "Retrieved context is empty.",
                "sources": []
            }

        # 4. Semantic Reranking (filter Top 20 down to Top 8)
        reranked_hits = self.reranker.rerank(question, candidates, top_k=8)

        # 5. Populate Cache
        self.cache.set(question, reranked_hits, filter_dict)

        # 6. Build Context & Citations
        return ContextBuilder.build(reranked_hits)
