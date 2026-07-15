from typing import List
from settings import logger

class EmbeddingModel:
    """
    Initializes and manages the local Sentence-Transformers model
    for dense vector embedding generation.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"[EmbeddingModel] Loading local model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
        except ImportError:
            logger.warning("[EmbeddingModel Warning] sentence-transformers package not found. Using mock vectors.")
            self.model = None

    def encode(self, text: str) -> List[float]:
        if self.model:
            vector = self.model.encode(text, normalize_embeddings=True)
            return vector.tolist()
        else:
            # Deterministic mock vector of 384 dimensions
            import numpy as np
            h = hash(text) % 2**32
            np.random.seed(h)
            vec = np.random.randn(384)
            norm = np.linalg.norm(vec)
            return (vec / norm).tolist()

    def encode_batch(self, texts: List[str]) -> List[List[float]]:
        if self.model:
            vectors = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
            return vectors.tolist()
        else:
            return [self.encode(t) for t in texts]
