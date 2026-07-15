# UPSC & State PCS Master AI Platform

This is a commercial-grade, production-ready AI platform designed to automate and enhance study notes creation, textbook summarization, Prelims MCQ generation, and Mains answer drafting for the **UPSC Civil Services Examination (CSE)** and **18 major State PCS exams**.

---

## 1. Directory Structure

The project repository is structured as a modular Python package adhering to PEP8, SOLID principles, and the Repository design pattern:

```text
upsc-master-project/
│
├── backend/                         # FastAPI core application logic
│   ├── authentication/              # JWT, password cryptography, access verification
│   │   ├── auth.py
│   │   └── router.py
│   ├── database/                    # SQLAlchemy connection & models
│   │   ├── connection.py
│   │   └── models.py
│   ├── pdf/                         # Text & table extractor engines
│   │   └── parser.py
│   ├── ocr/                         # Tesseract OCR integrations
│   │   └── tesseract_ocr.py
│   ├── chunking/                    # Semantic text-splitting models
│   │   └── semantic.py
│   ├── embeddings/                  # Dense vector generators (Local/APIs)
│   │   └── generator.py
│   ├── vector_database/             # ChromaDB vector store clients
│   │   └── chroma_store.py
│   ├── retrieval/                   # Hybrid query and Cross-Encoder reranker
│   │   └── engine.py
│   ├── citation/                    # Academic source citers
│   │   └── formatter.py
│   ├── validation/                  # Bolding, link, and grounding compliance audits
│   │   └── auditor.py
│   ├── generation/                  # Core AI generators (MCQs, Mains, Book, Translate)
│   │   ├── services.py
│   │   └── router.py
│   └── main.py                      # FastAPI initialization router
│
├── scripts/                         # Database migrations and administration
│   └── init_db.py                   # Creates database schemas in PostgreSQL
│
├── tests/                           # Unit and integration test suites
│   └── test_api.py
│
├── config.py                        # Pydantic Settings and configurations
├── settings.py                      # Logging standards and global constants
├── main.py                          # Reloading development server runner
├── Dockerfile                       # Python 3.12 production container setup
├── docker-compose.yml               # FastAPI, PostgreSQL, and Redis composition
└── requirements.txt                 # Absolute dependency checklist
```

---

## 2. Requirements & External Dependencies

The platform integrates several specialized libraries (listed in [requirements.txt](file:///d:/upsc master project/requirements.txt)):
*   **ChromaDB:** Local vector database.
*   **PyMuPDF & pdfplumber:** Double-engine PDF parser.
*   **pytesseract:** Python wrapper for Google's Tesseract-OCR.
*   **sentence-transformers:** For offline embedding generation (`all-MiniLM-L6-v2`) and cross-encoder reranking.
*   **asyncpg & SQLAlchemy:** Async database engine for PostgreSQL.
*   **redis:** Response caching layer.

---

## 3. Quick Start & Execution Guide

### Option A: Local Installation (Manual Setup)

1.  **Configure environment variables:**
    *   Create a `.env` file or export env vars mapping `DATABASE_URL`, `REDIS_URL`, and any API keys (e.g. `OPENAI_API_KEY`, `GEMINI_API_KEY`).
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Initialize Database Schema:**
    *   Ensure your local PostgreSQL instance is running, then create the tables:
    ```bash
    python scripts/init_db.py
    ```
4.  **Launch Server:**
    ```bash
    python main.py
    ```
    *   Access API documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### Option B: Docker Container Deployment (Recommended)

1.  **Launch the multi-container configuration:**
    ```bash
    docker-compose up --build -d
    ```
    *   This spins up the FastAPI app (`api`), a PostgreSQL 15 database (`db`), and a Redis cache instance (`redis`).
2.  **Verify container health:**
    ```bash
    docker-compose ps
    ```
3.  **Run tests:**
    ```bash
    python -m unittest tests/test_api.py
    ```
