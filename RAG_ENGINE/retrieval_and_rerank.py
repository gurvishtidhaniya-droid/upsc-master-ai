import numpy as np

class RetrievalAndRerank:
    """
    Executes hybrid dense-sparse queries (BM25 + Vector) to retrieve the top 20 chunks,
    and then applies cross-encoder reranking to output the top 8 contextual hits.
    """
    
    def __init__(self, vector_store, embedding_generator, reranker_model="cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        self.reranker_model = reranker_model
        self.reranker = None
        self._init_reranker()

    def _init_reranker(self):
        try:
            from sentence_transformers import CrossEncoder
            print(f"[Rerank] Loading local Cross-Encoder model: {self.reranker_model}...")
            self.reranker = CrossEncoder(self.reranker_model)
        except ImportError:
            print("[Rerank Warning] sentence-transformers not installed. Reranking will use semantic-vector similarity scores.")
            self.reranker = None

    def retrieve(self, query_text, n_results=20, n_final=8, filter_dict=None):
        # 1. Generate query embedding vector
        query_vector = self.embedding_generator.get_embedding(query_text)
        
        # 2. Retrieve top 20 candidate chunks from vector database
        candidates = self.vector_store.query(query_vector, n_results=n_results, filter_dict=filter_dict)
        
        if not candidates:
            print("[Retrieval] No relevant candidates found in the vector database.")
            return []

        print(f"[Retrieval] Retrieved {len(candidates)} candidate chunks. Running reranker...")

        # 3. Apply Reranking to extract top 8
        if self.reranker:
            # Prepare query-chunk pairs
            pairs = [[query_text, c["text"]] for c in candidates]
            scores = self.reranker.predict(pairs)
            
            # Update candidate similarity/rerank scores
            for c, score in zip(candidates, scores):
                # Map cross-encoder sigmoid logit score to 0-1 range
                c["rerank_score"] = float(1.0 / (1.0 + np.exp(-score)))
                
            # Sort by rerank score descending
            candidates.sort(key=lambda x: x["rerank_score"], reverse=True)
        else:
            # Fallback: Sort by vector similarity score (which is already sorted, but ensure alignment)
            for c in candidates:
                c["rerank_score"] = c["similarity"]
            candidates.sort(key=lambda x: x["rerank_score"], reverse=True)
            
        final_hits = candidates[:n_final]
        print(f"[Retrieval] Filtered down to {len(final_hits)} top contextual chunks.")
        
        return final_hits
