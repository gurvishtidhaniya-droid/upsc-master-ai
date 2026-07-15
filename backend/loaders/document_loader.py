import os
import json
import pandas as pd
from typing import Dict, Any
from docx import Document as DocxDocument
from pptx import Presentation

from backend.pdf.pdf_parser import PDFParser
from backend.pdf.table_extractor import TableExtractor
from backend.ocr.ocr_engine import OCREngine
from backend.loaders.metadata_extractor import MetadataExtractor
from backend.loaders.document_cleaner import DocumentCleaner
from backend.loaders.document_validator import DocumentValidator
from backend.chunking.chunking import SemanticChunker
from settings import logger

class DocumentLoader:
    """
    Main orchestrator for document ingestion. Loads various file formats,
    runs OCR if needed, extracts tables, cleans text, chunks semantically,
    validates the schema, and saves the output to disk as JSON.
    """

    def __init__(self):
        self.pdf_parser = PDFParser()
        self.ocr_engine = OCREngine()
        self.chunker = SemanticChunker()

    def load_and_process(self, file_path: str, output_dir: str = "d:/upsc master project/CACHE") -> str:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Source file not found: {file_path}")

        logger.info(f"Loading and processing document: {file_path}")
        ext = os.path.splitext(file_path)[1].lower()
        
        raw_text = ""
        tables_markdown = ""
        is_scanned = False
        pages_count = 1

        # 1. Parse based on file type
        if ext == '.pdf':
            pdf_data = self.pdf_parser.parse(file_path)
            raw_text = pdf_data["text"]
            is_scanned = pdf_data["is_scanned"]
            pages_count = pdf_data["pages_count"]

            if is_scanned:
                logger.info("PDF is scanned. Initiating OCR text extraction...")
                ocr_pages = self.ocr_engine.ocr_scanned_pdf(file_path)
                raw_text = "\n\n--- PAGE BREAK ---\n\n".join(ocr_pages)
            
            # Extract tables
            tables_markdown = TableExtractor.extract_tables_from_pdf(file_path)

        elif ext == '.docx':
            doc = DocxDocument(file_path)
            raw_text = "\n".join([p.text for p in doc.paragraphs])
            # Basic word table extraction
            tbls = []
            for t in doc.tables:
                data = [[cell.text.strip() for cell in row.cells] for row in t.rows]
                df = pd.DataFrame(data)
                tbls.append(df.to_markdown(index=False))
            tables_markdown = "\n\n".join(tbls)

        elif ext == '.pptx':
            prs = Presentation(file_path)
            slides_text = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slides_text.append(shape.text.strip())
            raw_text = "\n".join(slides_text)

        elif ext in ['.txt', '.md', '.markdown']:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                raw_text = f.read()

        elif ext in ['.csv', '.xlsx', '.xls']:
            df = pd.read_csv(file_path) if ext == '.csv' else pd.read_excel(file_path)
            raw_text = df.to_markdown(index=False)
            tables_markdown = raw_text
            
        else:
            raise ValueError(f"Unsupported file format: {ext}")

        # 2. Clean Text
        cleaned_text = DocumentCleaner.clean_text(raw_text)

        # 3. Extract Metadata
        meta = MetadataExtractor.extract_basic_metadata(file_path, cleaned_text)
        meta["is_scanned"] = is_scanned
        meta["pages"] = pages_count

        # 4. Generate Chunks
        chunks = self.chunker.split_text(cleaned_text, source_metadata=meta)
        # Assign pages to chunks
        for idx, chunk in enumerate(chunks):
            chunk["metadata"]["page"] = (idx // 2) + 1

        # 5. Compile final JSON payload
        doc_json = {
            "raw_text": cleaned_text,
            "tables": tables_markdown,
            "metadata": meta,
            "chunks": chunks
        }

        # 6. Validate Schema
        if not DocumentValidator.validate_processed_document(doc_json):
            raise ValueError("Processed document JSON failed schema validation checks.")

        # 7. Save output as JSON
        os.makedirs(output_dir, exist_ok=True)
        file_base = os.path.splitext(os.path.basename(file_path))[0]
        json_out_path = os.path.join(output_dir, f"{file_base}_processed.json")
        
        with open(json_out_path, 'w', encoding='utf-8') as f:
            json.dump(doc_json, f, ensure_ascii=False, indent=2)
            
        logger.info(f"Ingestion completed. Saved JSON metadata mapping to: {json_out_path}")
        return json_out_path
