# Vector Database Schema & Storage Configuration

This module configures the database storage, embedding indexing, and metadata schemas for the vector store.

---

## 1. Supported Vector Databases (Step 5)

The system supports integration with the following Vector Stores based on workspace scale:

*   **FAISS / ChromaDB:** Local, lightweight storage (default for single-user offline setups).
*   **Qdrant / Milvus:** Highly scalable, distributed storage (preferred for multi-user production-grade environments).

---

## 2. Metadata Schema & Indexing

Every vector embedding is stored alongside a structured metadata payload:

```json
{
  "chunk_id": "string (doc_name_hash_index)",
  "source_file": "string (file path)",
  "file_type": "string (pdf/docx/md/txt)",
  "exam_target": "array [UPSC, HCS, UPPSC, BPSC, RAS, etc.]",
  "gs_paper": "string (GS1/GS2/GS3/GS4/CSAT/Optional)",
  "syllabus_keyword": "array [micro-topic matches]",
  "state_relevance": "string (National / specific State name)",
  "publication_year": "int (e.g., 2025)",
  "authority_level": "int (1: Govt, 2: Standard Text, 3: Secondary)"
}
```

---

## 3. Vector Indexing Pipeline

1.  Read parsed chunk.
2.  Pass text to the **Embedding Engine**.
3.  Combine generated vector with the metadata payload.
4.  Write to the Vector Database, indexing by cosine similarity distance.
5.  Maintain a local hash table mapping chunk IDs to raw workspace paths to ensure immediate document retrieval.
