import numpy as np
from config import settings
from settings import logger

class EmbeddingGenerator:
    """
    Service class for generating dense vector embeddings from text inputs.
    Supports local Sentence-Transformers or cloud APIs (OpenAI/Gemini/Claude).
    """

    def __init__(self):
        self.provider = settings.EMBEDDING_PROVIDER
        self.model_name = settings.EMBEDDING_MODEL_NAME
        self.model = None
        self._init_model()

    def _init_model(self):
        if self.provider == "local":
            try:
                from sentence_transformers import SentenceTransformer
                logger.info(f"Loading local Sentence-Transformer model: {self.model_name}...")
                self.model = SentenceTransformer(self.model_name)
            except ImportError:
                logger.warning("sentence-transformers package not installed. Running mock vector generator.")
                self.model = None

    def embed_text(self, text: str) -> list:
        if self.provider == "local" and self.model:
            vector = self.model.encode(text, normalize_embeddings=True)
            return vector.tolist()
        elif self.provider == "openai" and settings.OPENAI_API_KEY:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.embeddings.create(
                input=[text],
                model=self.model_name
            )
            return response.data[0].embedding
        else:
            # Fallback mock embedding: 384 dimensions
            h = hash(text) % 2**32
            np.random.seed(h)
            vec = np.random.randn(384)
            norm = np.linalg.norm(vec)
            normalized_vec = (vec / norm).tolist()
            return normalized_vec

    def embed_batch(self, texts: list) -> list:
        if self.provider == "local" and self.model:
            vectors = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
            return vectors.tolist()
        else:
            return [self.embed_text(t) for t in texts]
