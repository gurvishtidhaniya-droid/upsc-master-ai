# Vector Search & Retrieval Engine

This module defines the search execution logic, hybrid search pipelines, and context retrieval configurations.

---

## 1. Hybrid Search Architecture

To ensure high accuracy, the system uses a **Hybrid Search** configuration that combines keyword matching with semantic matching:

```
                  ┌──────────────────────────────┐
                  │          User Query          │
                  └──────────────┬───────────────┘
                                 │
         ┌───────────────────────┴───────────────────────┐
         ▼                                               ▼
  ┌─────────────┐                                 ┌─────────────┐
  │   Dense     │                                 │   Sparse    │
  │ Vector Search│                                 │ BM25 Search │
  │(Semantic Fit)│                                 │(Keyword Fit)│
  └──────┬──────┘                                 └──────┬──────┘
         │                                               │
         └───────────────────────┬───────────────────────┘
                                 │
                  ┌──────────────▼──────────────┐
                  │    Reciprocal Rank Fusion   │
                  │         (RRF Merger)        │
                  └──────────────┬───────────────┘
                                 │
                  ┌──────────────▼──────────────┐
                  │     Retrieve Top 20 Chunks  │
                  └─────────────────────────────┘
```

---

## 2. Top-20 Retrieval Rules (Step 6)

1.  **Generate Query Vector:** Convert the user's question into an embedding vector using the active model.
2.  **Dense Retrieval:** Retrieve the top 30 chunks by cosine similarity score from the Vector Database.
3.  **Sparse Retrieval:** Run a BM25 keyword search across the document indices, retrieving the top 30 chunks.
4.  **Reciprocal Rank Fusion (RRF):** Combine the dense and sparse search results, sorting by their merged rank score.
5.  **Output Filter:** Slice the top-ranked results to extract the **Top 20 relevant chunks** for reranking.
