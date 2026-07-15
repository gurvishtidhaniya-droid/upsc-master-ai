import os
import pytesseract
from typing import List, Dict, Any
from backend.pdf.parser import PDFParser
from backend.ocr.tesseract_ocr import TesseractOCR
from backend.chunking.semantic import SemanticChunker
from backend.embeddings.generator import EmbeddingGenerator
from backend.vector_database.chroma_store import ChromaStore
from backend.retrieval.engine import RetrievalEngine
from backend.citation.formatter import CitationFormatter
from backend.indexing.index_manager import IndexManager
from settings import logger

class RAGOrchestrator:
    """
    Main orchestrator coordinating document parsing, scanned page OCR, chunking,
    embedding generation, vector queries, BM25 hybrid search, reranking, and verification.
    """

    def __init__(self):
        self.parser = PDFParser()
        self.ocr = TesseractOCR()
        self.chunker = SemanticChunker()
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = ChromaStore()
        self.retrieval_engine = RetrievalEngine(self.vector_store, self.embedding_generator)
        self.index_manager = IndexManager()
        self.last_ingested_chunk_count = 0

    def get_file_hash(self, file_path: str) -> str:
        import hashlib
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()

    def ingest_document(self, file_path: str, metadata: Dict[str, Any] = None) -> bool:
        self.last_ingested_chunk_count = 0
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False

        file_hash = self.get_file_hash(file_path)
        # Check if already indexed and unchanged
        if self.index_manager.is_file_indexed(file_path, file_hash):
            logger.info(f"Skipping indexing: '{file_path}' is already indexed and unchanged.")
            return True

        self.index_manager.update_status(file_path, "indexing", file_hash)
        logger.info(f"Ingesting: {file_path}")

        try:
            # Clean old chunks of this file if updated/modified
            self.vector_store.delete_by_source(file_path)

            ext = os.path.splitext(file_path)[1].lower()
            pages_data = []
            is_scanned = False

            if ext == '.pdf':
                parsed = self.parser.parse_pdf(file_path)
                pages_data = parsed["pages"]
                is_scanned = parsed["is_scanned"]

                if is_scanned:
                    logger.info(f"PDF is scanned. Running Tesseract OCR page-by-page on {file_path}...")
                    # Process page by page OCR to preserve exact page numbers
                    import fitz
                    from PIL import Image
                    from backend.ocr.image_preprocessor import ImagePreprocessor

                    doc = fitz.open(file_path)
                    pages_data = []
                    ocr_failed_warning = False
                    for idx, page in enumerate(doc):
                        page_num = idx + 1
                        text = ""
                        if not ocr_failed_warning:
                            try:
                                pix = page.get_pixmap(dpi=150)
                                img_data = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                                
                                # Preprocess image
                                processed_img = ImagePreprocessor.preprocess_for_ocr(img_data)
                                text = pytesseract.image_to_string(processed_img, lang="eng+hin")
                            except Exception as ocr_e:
                                logger.warning(f"OCR failed for {os.path.basename(file_path)} page {page_num}: {str(ocr_e)}. Skipping remaining page OCRs.")
                                ocr_failed_warning = True
                                text = "OCR Service Unavailable: Missing Tesseract binary."
                        
                        pages_data.append({
                            "page_number": page_num,
                            "text": text,
                            "headings": [],
                            "tables": "",
                            "has_images": len(page.get_images()) > 0
                        })
            else:
                raw_text = ""
                tables = ""
                if ext == '.docx':
                    from docx import Document as DocxDocument
                    doc = DocxDocument(file_path)
                    raw_text = "\n".join([p.text for p in doc.paragraphs])
                    tbls = []
                    import pandas as pd
                    for t in doc.tables:
                        data = [[cell.text.strip() for cell in row.cells] for row in t.rows]
                        df = pd.DataFrame(data)
                        tbls.append(df.to_markdown(index=False))
                    tables = "\n\n".join(tbls)
                elif ext == '.pptx':
                    from pptx import Presentation
                    prs = Presentation(file_path)
                    slides = []
                    for idx, slide in enumerate(prs.slides):
                        slides.append(f"\n\n## Slide {idx + 1}\n")
                        for shape in slide.shapes:
                            if hasattr(shape, "text") and shape.text.strip():
                                slides.append(shape.text.strip())
                    raw_text = "\n".join(slides)
                elif ext in ['.txt', '.md', '.markdown']:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        raw_text = f.read()
                elif ext in ['.csv', '.xlsx', '.xls']:
                    import pandas as pd
                    df = pd.read_csv(file_path) if ext == '.csv' else pd.read_excel(file_path)
                    raw_text = df.to_markdown(index=False)
                    tables = raw_text

                pages_data = [{
                    "page_number": 1,
                    "text": raw_text,
                    "headings": [],
                    "tables": tables,
                    "has_images": False
                }]

            doc_meta = {
                "source_file": file_path,
                "file_name": os.path.basename(file_path),
                "is_scanned": is_scanned,
                "document_version": 1.0
            }
            if metadata:
                doc_meta.update(metadata)

            # Chunk document
            chunks = self.chunker.split(pages_data, source_metadata=doc_meta)
            if not chunks:
                logger.warning(f"No chunks extracted from document: {file_path}")
                self.index_manager.update_status(file_path, "failed", file_hash, "No chunks extracted")
                return False

            self.last_ingested_chunk_count = len(chunks)

            # Format and validate metadata
            from backend.vector_database.metadata_store import MetadataStore
            texts = []
            metas = []
            for c in chunks:
                texts.append(c["text"])
                metas.append(MetadataStore.validate_and_format(c["metadata"]))

            # Generate vector embeddings
            logger.info(f"Generating vectors for {len(texts)} chunks...")
            embeddings = self.embedding_generator.embed_batch(texts)

            # Save to persistent database
            self.vector_store.insert(texts, embeddings, metas)

            # Re-initialize/Update BM25 index on new ingestion
            if hasattr(self.retrieval_engine.hybrid_search, "_update_bm25_index"):
                self.retrieval_engine.hybrid_search._update_bm25_index()

            self.index_manager.update_status(file_path, "indexed", file_hash)
            logger.info(f"Successfully loaded and indexed: {os.path.basename(file_path)}")
            return True

        except Exception as e:
            logger.error(f"Failed to ingest document {file_path}: {str(e)}", exc_info=True)
            self.index_manager.update_status(file_path, "failed", file_hash, str(e))
            return False

    def ingest_directory(self, dir_path: str, metadata: Dict[str, Any] = None) -> None:
        if not os.path.exists(dir_path):
            logger.error(f"Directory not found: {dir_path}")
            return

        logger.info(f"Scanning directory recursively for documents: {dir_path}")
        supported_exts = ['.pdf', '.docx', '.pptx', '.txt', '.md', '.markdown', '.csv', '.xlsx']
        for root, _, files in os.walk(dir_path):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in supported_exts:
                    full_path = os.path.join(root, file)
                    self.ingest_document(full_path, metadata=metadata)

    def query(self, question: str, filter_dict: Dict[str, Any] = None) -> dict:
        """
        Queries the RAG pipeline to retrieve top 8 relevant chunks,
        reranks them, builds a formatted context prompt, and extracts sources.
        """
        # 1. Retrieve & Rerank (Top 8)
        hits = self.retrieval_engine.query(question, n_candidates=20, n_final=8, filter_dict=filter_dict)
        
        if not hits:
            return {
                "context_prompt": "No retrieved context is available.",
                "sources": []
            }

        # 2. Build Context Prompt & Insert Citations
        context_blocks = []
        sources = []
        
        # Prioritize government sources over standard textbooks
        def get_priority(h):
            src = h["metadata"].get("source_file", "").lower()
            gov_keys = ["survey", "budget", "pib", "prs", "niti", "act", "constitution", "judgment"]
            return 1 if any(k in src for k in gov_keys) else 2

        sorted_hits = sorted(hits, key=lambda x: (get_priority(x), -x.get("rerank_score", 0)))

        for i, hit in enumerate(sorted_hits):
            meta = hit["metadata"]
            file_path = meta.get("source_file", "Unknown")
            page = meta.get("page", "N/A")
            citation_key = CitationFormatter.get_citation(file_path, str(page))
            
            block = (
                f"--- CONTEXT BLOCK {i + 1} | Source: {citation_key} ---\n"
                f"Content:\n{hit['text']}\n"
            )
            context_blocks.append(block)
            sources.append({
                "citation": citation_key,
                "file": file_path,
                "page": page,
                "score": hit.get("rerank_score", 0.0)
            })

        system_context = (
            "You are a senior UPSC faculty member. Use ONLY the retrieved context below to answer the user's question.\n"
            "Cite your sources directly using the citation keys (e.g. [Laxmikanth Indian Polity 7th Edition Page 12]).\n\n"
            "RETRIEVED CONTEXT:\n" + "\n".join(context_blocks)
        )

        return {
            "context_prompt": system_context,
            "sources": sources
        }
