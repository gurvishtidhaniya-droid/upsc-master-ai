# Semantic Reranking Engine

This module defines the final filtering and reranking workflow for the retrieved document chunks, reducing noise and focusing context.

---

## 1. Reranking Workflow (Step 7)

Raw vector databases can return chunks with high cosine similarity but low contextual alignment. The Reranker runs a deep semantic similarity pass:

```
[Top 20 Retrieved Chunks] ──► [Cross-Encoder Model] ──► [Filter Top 8 Chunks]
```

### Steps:
1.  **Input Feed:** Feed the user query and the list of Top 20 retrieved chunks to the reranker.
2.  **Cross-Encoder Re-scoring:** Use a Cross-Encoder model (e.g. *BGE-Reranker-Large*, *Cohere Rerank v3*) to evaluate the exact semantic relationship between the query and each chunk. Unlike bi-encoders (vector database), cross-encoders evaluate query and document text simultaneously, yielding highly accurate relevance scores.
3.  **Sort & Filter:** Sort the chunks based on the reranked scores.
4.  **Keep Top 8:** Extract the **Top 8 most relevant chunks** for final context building. Discard the remaining 12 chunks.
