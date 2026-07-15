from typing import List, Optional
from config import settings
from backend.embeddings.embedding_model import EmbeddingModel
from settings import logger

class EmbeddingService:
    """
    High-level orchestrator service for embedding generation.
    Routes encoding requests to local models or external APIs.
    """

    def __init__(self):
        self.provider = settings.EMBEDDING_PROVIDER
        self.local_model = None
        self._init_provider()

    def _init_provider(self) -> None:
        if self.provider == "local":
            self.local_model = EmbeddingModel(model_name=settings.EMBEDDING_MODEL_NAME)
        else:
            logger.info(f"[EmbeddingService] Using cloud API provider: {self.provider}")

    def get_embedding(self, text: str) -> List[float]:
        if self.provider == "local" and self.local_model:
            return self.local_model.encode(text)
        elif self.provider == "openai" and settings.OPENAI_API_KEY:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.embeddings.create(
                input=[text],
                model=settings.EMBEDDING_MODEL_NAME
            )
            return response.data[0].embedding
        else:
            # Fallback to local encoder or mock encoder
            if not self.local_model:
                self.local_model = EmbeddingModel()
            return self.local_model.encode(text)

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        if self.provider == "local" and self.local_model:
            return self.local_model.encode_batch(texts)
        else:
            return [self.get_embedding(t) for t in texts]
