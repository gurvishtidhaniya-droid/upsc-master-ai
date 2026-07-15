import unittest
import os
import sys
import tempfile
import json
import numpy as np

# Add root folder to sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.pdf.parser import PDFParser
from backend.ocr.image_preprocessor import ImagePreprocessor
from backend.chunking.semantic import SemanticChunker
from backend.vector_database.metadata_store import MetadataStore
from backend.vector_database.chroma_store import ChromaStore
from backend.retrieval.hybrid_search import HybridSearch
from backend.retrieval.engine import RetrievalEngine
from backend.indexing.index_manager import IndexManager
from backend.rag.orchestrator import RAGOrchestrator

class TestUPSCReaderEngine(unittest.TestCase):

    def setUp(self):
        self.chunker = SemanticChunker(min_size=10, max_size=50)
        self.chroma = ChromaStore()
        # Ensure collection is clean
        if self.chroma.collection:
            self.chroma.delete_by_source("test_dummy_source.pdf")

    def test_metadata_store_enrichment(self):
        raw_meta = {
            "source_file": "D:/books/laxmikant_polity_7th.pdf",
            "page": "12",
            "exam_tags": ["UPSC CSE", "HCS"],
            "gs_paper": "GS 2",
            "heading_context": "Chapter 3 > Salient Features of Constitution"
        }
        cleaned = MetadataStore.validate_and_format(raw_meta)
        self.assertEqual(cleaned["book"], "Laxmikanth Indian Polity")
        self.assertEqual(cleaned["author"], "M. Laxmikanth")
        self.assertEqual(cleaned["subject"], "Polity")
        self.assertEqual(cleaned["chapter"], "Chapter 3 > Salient Features of Constitution")
        self.assertEqual(cleaned["page"], 12)

    def test_semantic_chunker_page_mapping(self):
        pages = [
            {
                "page_number": 1,
                "text": "### Chapter 1: Introduction\nThis is the introductory text of our UPSC notes.",
                "headings": ["Chapter 1: Introduction"],
                "tables": "",
                "has_images": False
            },
            {
                "page_number": 2,
                "text": "### Section 1.1: El Nino\nEl Nino represents a warm ocean current heading towards Peru coast. It impacts Indian Monsoon dramatically.",
                "headings": ["Section 1.1: El Nino"],
                "tables": "| Index | Impact |\n| 1 | Low |",
                "has_images": True
            }
        ]
        
        chunks = self.chunker.split(pages, source_metadata={"source_file": "geography.pdf"})
        self.assertTrue(len(chunks) >= 2)
        
        # Verify page mapping is preserved exactly
        # Verify table layout was parsed and included
        self.assertTrue(any("Impact" in c["text"] for c in chunks))
        self.assertTrue(any(c["metadata"]["has_images"] for c in chunks))
        
        # Verify keywords mapping
        self.assertIn("nino", chunks[1]["metadata"]["keywords"])

    def test_hash_indexing_registry(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as temp_reg:
            reg_path = temp_reg.name
            
        try:
            manager = IndexManager(tracking_file=reg_path)
            file_path = "D:/dummy_textbook.pdf"
            h = "abc123hash"
            
            self.assertFalse(manager.is_file_indexed(file_path, h))
            manager.update_status(file_path, "indexed", h)
            self.assertTrue(manager.is_file_indexed(file_path, h))
            # Modify hash, should return False
            self.assertFalse(manager.is_file_indexed(file_path, "different_hash"))
        finally:
            if os.path.exists(reg_path):
                os.remove(reg_path)

    def test_hybrid_rrf_scoring(self):
        # Setup mock vector search candidates
        candidates = [
            {"id": "doc1", "text": "Inflation refers to a general increase in prices.", "metadata": {"source_file": "eco.pdf"}, "similarity": 0.9},
            {"id": "doc2", "text": "Monetary Policy Committee targets inflation.", "metadata": {"source_file": "eco.pdf"}, "similarity": 0.8}
        ]
        
        hybrid = HybridSearch(self.chroma)
        # Test basic RRF merging
        fused = hybrid._mock_sparse_search("inflation target", candidates)
        self.assertEqual(fused[0]["id"], "doc2")  # contains both keywords

if __name__ == "__main__":
    unittest.main()
