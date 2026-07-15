import unittest
import os
import sys

# Add root folder to sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.embeddings.embedding_model import EmbeddingModel
from backend.vector_database.vector_cache import VectorCache
from backend.vector_database.metadata_store import MetadataStore
from backend.citation.formatter import CitationFormatter
from backend.retrieval.context_builder import ContextBuilder

class TestRAGCoreEngine(unittest.TestCase):

    def setUp(self):
        self.encoder = EmbeddingModel()
        self.cache = VectorCache(ttl_seconds=5)

    def test_mock_vector_dimension(self):
        vec = self.encoder.encode("test text query")
        self.assertEqual(len(vec), 384)

    def test_vector_cache_ttl(self):
        query = "What is inflation?"
        data = [{"id": "1", "text": "Inflation is..."}]
        
        self.cache.set(query, data)
        cached = self.cache.get(query)
        self.assertIsNotNone(cached)
        self.assertEqual(cached[0]["id"], "1")
        
        # Test clear
        self.cache.clear()
        self.assertIsNone(self.cache.get(query))

    def test_metadata_store_validation(self):
        raw_meta = {
            "source_file": "D:/test.pdf",
            "file_name": "test.pdf",
            "page": "5",
            "exam_targets": ["UPSC CSE", "HCS"],
            "gs_paper": "GS 2"
        }
        cleaned = MetadataStore.validate_and_format(raw_meta)
        self.assertEqual(cleaned["page"], 5)
        self.assertEqual(cleaned["exam_targets"], "UPSC CSE,HCS")
        self.assertEqual(cleaned["document_version"], 1.0)

    def test_citation_formatter(self):
        cite = CitationFormatter.get_citation("D:/books/laxmikant.pdf", "231")
        self.assertEqual(cite, "[Laxmikanth Indian Polity 7th Edition Page 231]")
        
        cite_survey = CitationFormatter.get_citation("D:/reports/economic_survey_2025.pdf", "15")
        self.assertEqual(cite_survey, "[Economic Survey Page 15]")

    def test_context_builder(self):
        chunks = [
            {
                "text": "This is a document segment",
                "metadata": {"source_file": "doc.pdf", "page": 1},
                "rerank_score": 0.95
            }
        ]
        result = ContextBuilder.build(chunks)
        self.assertIn("RETRIEVED REFERENCE BLOCKS:", result["context_prompt"])
        self.assertEqual(len(result["sources"]), 1)
        self.assertEqual(result["sources"][0]["page"], 1)

if __name__ == "__main__":
    unittest.main()
