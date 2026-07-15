# Embedding Generation Engine

This module configures the generation of mathematical vector representations (embeddings) from text chunks.

---

## 1. Supported Embedding Models (Step 4)

The system is configured to support the following state-of-the-art embedding models:

*   **text-embedding-3-large (OpenAI):** High-dimensional, dense representations (default for cloud-connected environments).
*   **BGE-Large-EN-v1.5 / BGE-M3 (HuggingFace):** Excellent bilingual (English/Hindi) semantic models (default for local, offline execution).
*   **Cohere V3 Embed:** Optimized specifically for RAG search applications.

---

## 2. Embedding Generation Pipeline

```
[Text Chunk Input] ──► [Model Tokenizer] ──► [Vector Generation] ──► [Normalise Vector]
```

### Steps:
1.  **Tokenization:** Clean the text chunk by removing excessive whitespaces and parsing Unicode characters.
2.  **Generate Vectors:** Pass the cleaned text to the active model.
3.  **Vector Normalization:** Normalize the generated vector output to ensure cosine similarity searches perform optimally.
4.  **Error Handling:** If an embedding call fails (e.g. rate limit, network timeout), queue the chunk for retry (maximum 3 attempts) before logging a pipeline error.
