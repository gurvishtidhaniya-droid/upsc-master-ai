import re
from typing import List, Dict, Any, Optional
from backend.vector_database.chroma_manager import ChromaManager
from settings import logger

class HybridSearch:
    """
    Executes dense vector queries, sparse BM25 lookup (via rank-bm25), and merges
    them with exact keyword matches using Reciprocal Rank Fusion (RRF).
    """

    def __init__(self, chroma_manager: ChromaManager):
        self.chroma_manager = chroma_manager
        self.bm25 = None
        self.corpus_chunks = []

    def _update_bm25_index(self):
        try:
            if not self.chroma_manager.collection:
                logger.warning("[BM25] ChromaDB collection not active. Skipping BM25 indexing.")
                return
            
            logger.info("[BM25] Refreshing in-memory BM25 index from ChromaDB...")
            data = self.chroma_manager.collection.get(include=["documents", "metadatas"])
            if not data or not data["documents"]:
                logger.info("[BM25] ChromaDB collection is empty. BM25 corpus is empty.")
                self.bm25 = None
                self.corpus_chunks = []
                return
            
            self.corpus_chunks = []
            tokenized_corpus = []
            
            for doc, meta, cid in zip(data["documents"], data["metadatas"], data["ids"]):
                self.corpus_chunks.append({
                    "id": cid,
                    "text": doc,
                    "metadata": meta
                })
                # Basic tokenization
                tokens = [w.lower() for w in re.findall(r'\b\w+\b', doc)]
                tokenized_corpus.append(tokens)
                
            from rank_bm25 import BM25Okapi
            self.bm25 = BM25Okapi(tokenized_corpus)
            logger.info(f"[BM25] Successfully built BM25 index with {len(self.corpus_chunks)} chunks.")
        except Exception as e:
            logger.error(f"[BM25 Error] Failed to update BM25 index: {str(e)}", exc_info=True)
            self.bm25 = None
            self.corpus_chunks = []

    def search(self, query_text: str, query_embedding: List[float], n_results: int = 20, filter_dict: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        # 1. Update/Refresh BM25 if not initialized or corpus is empty
        if self.bm25 is None or not self.corpus_chunks:
            self._update_bm25_index()

        # 2. Execute Dense Vector Query
        dense_results = self.chroma_manager.search(query_embedding, n_results=n_results*2, filter_dict=filter_dict)
        
        # 3. Execute Sparse BM25 Retrieval
        sparse_results = []
        if self.bm25 and self.corpus_chunks:
            query_tokens = [w.lower() for w in re.findall(r'\b\w+\b', query_text)]
            scores = self.bm25.get_scores(query_tokens)
            
            scored_candidates = []
            for idx, score in enumerate(scores):
                c = self.corpus_chunks[idx]
                if filter_dict:
                    # Match filters if specified
                    match = True
                    for k, v in filter_dict.items():
                        if c["metadata"].get(k) != v:
                            match = False
                            break
                    if not match:
                        continue
                scored_candidates.append((score, c))
            
            # Sort candidates by BM25 score descending
            scored_candidates.sort(key=lambda x: x[0], reverse=True)
            for score, c in scored_candidates[:n_results*2]:
                c_copy = c.copy()
                c_copy["similarity"] = float(score)
                sparse_results.append(c_copy)
        else:
            sparse_results = self._mock_sparse_search(query_text, dense_results)

        # 4. Keyword Match Boosting (simple keyword overlap)
        keyword_results = []
        keywords = set(query_text.lower().split())
        for r in (dense_results + sparse_results):
            text_lower = r["text"].lower()
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > 0:
                rc = r.copy()
                rc["similarity"] = float(matches) / len(keywords)
                keyword_results.append(rc)

        # 5. Reciprocal Rank Fusion (RRF)
        rrf_scores = {}
        rrf_constant = 60.0  # Standard constant to smooth ranking impact

        # Helper to compute and accumulate rank scores
        def add_ranks(results):
            for rank_idx, doc in enumerate(results):
                doc_id = doc["id"]
                score_contrib = 1.0 / (rrf_constant + rank_idx + 1)
                if doc_id in rrf_scores:
                    rrf_scores[doc_id]["score"] += score_contrib
                else:
                    rrf_scores[doc_id] = {
                        "doc": doc,
                        "score": score_contrib
                    }

        add_ranks(dense_results)
        add_ranks(sparse_results)
        add_ranks(keyword_results)

        # Sort and compile Top K
        fused_docs = []
        for doc_id, score_payload in rrf_scores.items():
            doc = score_payload["doc"]
            doc["similarity"] = score_payload["score"]
            fused_docs.append(doc)

        fused_docs.sort(key=lambda x: x["similarity"], reverse=True)
        return fused_docs[:n_results]

    def _mock_sparse_search(self, query: str, candidate_pool: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        import re
        query_words = [w.lower() for w in re.findall(r'\b\w+\b', query)]
        scored_candidates = []
        
        for item in candidate_pool:
            text_lower = item["text"].lower()
            matches = 0
            for qw in query_words:
                # Basic clean of word (singularize standard words ending with 's')
                clean_qw = re.sub(r's$', '', qw) if qw.endswith('s') and len(qw) > 3 else qw
                if clean_qw in text_lower:
                    matches += 1
            
            # Simple TF representation
            tf_score = matches / len(query_words) if query_words else 0
            
            item_copy = item.copy()
            item_copy["sparse_score"] = tf_score
            scored_candidates.append(item_copy)
            
        scored_candidates.sort(key=lambda x: x["sparse_score"], reverse=True)
        return scored_candidates
