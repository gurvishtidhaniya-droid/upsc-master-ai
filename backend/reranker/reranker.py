import numpy as np
from typing import List, Dict, Any
from settings import logger

class Reranker:
    """
    Reranks candidate retrieved chunks using a Cross-Encoder transformer model
    to calculate precise semantic similarity logits.
    """

    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        try:
            from sentence_transformers import CrossEncoder
            logger.info(f"[Reranker] Loading Cross-Encoder: {self.model_name}")
            self.model = CrossEncoder(self.model_name)
        except ImportError:
            logger.warning("[Reranker Warning] CrossEncoder failed to load. Falling back to vector cosine score.")
            self.model = None

    def rerank(self, query: str, candidates: List[Dict[str, Any]], top_k: int = 8) -> List[Dict[str, Any]]:
        if not candidates:
            return []

        if self.model:
            pairs = [[query, c["text"]] for c in candidates]
            scores = self.model.predict(pairs)
            for c, score in zip(candidates, scores):
                # Sigmoid scaling
                c["rerank_score"] = float(1.0 / (1.0 + np.exp(-score)))
        else:
            for c in candidates:
                c["rerank_score"] = c["similarity"]
                
        # Sort by rerank score descending
        candidates.sort(key=lambda x: x["rerank_score"], reverse=True)
        return candidates[:top_k]
