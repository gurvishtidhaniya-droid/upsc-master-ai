import os

class EmbeddingGenerator:
    """
    Generates semantic vector embeddings for text chunks.
    Supports offline local Sentence-Transformers and cloud API models.
    """
    
    def __init__(self, provider="local", model_name="all-MiniLM-L6-v2", api_key=None):
        self.provider = provider
        self.model_name = model_name
        self.api_key = api_key
        self.model = None

        if self.provider == "local":
            try:
                from sentence_transformers import SentenceTransformer
                print(f"[Embedding] Loading local Sentence-Transformer model: {model_name}...")
                self.model = SentenceTransformer(model_name)
            except ImportError:
                print("[Embedding Warning] sentence-transformers package not installed. Falling back to dummy mock embeddings.")
                self.model = None

    def get_embedding(self, text):
        if self.provider == "local" and self.model:
            # Generate local vector
            vector = self.model.encode(text, normalize_embeddings=True)
            return vector.tolist()
        elif self.provider == "openai":
            # API embedding generation
            import openai
            if self.api_key:
                openai.api_key = self.api_key
            response = openai.Embedding.create(
                input=[text],
                model=self.model_name
            )
            return response['data'][0]['embedding']
        else:
            # Dummy embedding fallback for testing (384 dimensions to match MiniLM)
            import numpy as np
            # Seed based on text hash to make it deterministic
            h = hash(text) % 2**32
            np.random.seed(h)
            vector = np.random.randn(384)
            norm = np.linalg.norm(vector)
            normalized_vector = (vector / norm).tolist()
            return normalized_vector

    def get_embeddings_batch(self, texts):
        if self.provider == "local" and self.model:
            vectors = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
            return vectors.tolist()
        else:
            return [self.get_embedding(t) for t in texts]
