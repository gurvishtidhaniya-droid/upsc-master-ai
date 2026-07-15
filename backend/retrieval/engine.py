import numpy as np
from typing import List, Dict, Any
from backend.vector_database.chroma_store import ChromaStore
from backend.embeddings.generator import EmbeddingGenerator
from settings import logger

class RetrievalEngine:
    """
    Service class executing hybrid semantic vector queries and Cross-Encoder reranking.
    """

    def __init__(self, vector_store: ChromaStore, embedding_generator: EmbeddingGenerator, reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        self.reranker_model = reranker_model
        self.reranker = None
        
        from backend.retrieval.hybrid_search import HybridSearch
        self.hybrid_search = HybridSearch(self.vector_store)
        self._init_reranker()

    def _init_reranker(self):
        try:
            from sentence_transformers import CrossEncoder
            logger.info(f"Loading Cross-Encoder reranker: {self.reranker_model}...")
            self.reranker = CrossEncoder(self.reranker_model)
        except ImportError:
            logger.warning("sentence-transformers CrossEncoder failed to import. Falling back to vector similarity scoring.")
            self.reranker = None

    def query(self, query_text: str, n_candidates: int = 20, n_final: int = 8, filter_dict: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        # 1. Embed query
        query_vector = self.embedding_generator.embed_text(query_text)
        
        # 2. Retrieve candidates via Hybrid Search
        candidates = self.hybrid_search.search(query_text, query_vector, n_results=n_candidates, filter_dict=filter_dict)
        
        if not candidates:
            logger.info("Hybrid search query returned zero candidates.")
            return []

        # 3. Apply semantic re-ranking
        if self.reranker:
            pairs = [[query_text, c["text"]] for c in candidates]
            scores = self.reranker.predict(pairs)
            for c, score in zip(candidates, scores):
                c["rerank_score"] = float(1.0 / (1.0 + np.exp(-score)))  # Map to sigmoid probability
            candidates.sort(key=lambda x: x["rerank_score"], reverse=True)
        else:
            for c in candidates:
                c["rerank_score"] = c["similarity"]
            candidates.sort(key=lambda x: x["rerank_score"], reverse=True)

        return candidates[:n_final]
