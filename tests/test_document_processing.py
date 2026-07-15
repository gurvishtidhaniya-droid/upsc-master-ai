import unittest
import os
import sys

# Add root folder to sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.chunking.chunking import SemanticChunker
from backend.loaders.document_cleaner import DocumentCleaner
from backend.loaders.document_validator import DocumentValidator
from backend.loaders.metadata_extractor import MetadataExtractor

class TestDocumentProcessingEngine(unittest.TestCase):

    def test_document_cleaner(self):
        dirty_text = "Hello   world! \r\n This\x00 is a \t test  line.\n\n\n\nNext section."
        clean = DocumentCleaner.clean_text(dirty_text)
        self.assertNotIn("\r", clean)
        self.assertNotIn("\x00", clean)
        self.assertIn("Hello world!", clean)
        self.assertIn("Next section.", clean)

    def test_semantic_chunker(self):
        text = "# Section 1\n" + "word " * 600 + "\n# Section 2\n" + "word " * 600
        chunker = SemanticChunker(min_size=200, max_size=500)
        chunks = chunker.split_text(text)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertIn("Section Context: Section 1", chunks[0]["text"])

    def test_metadata_extractor(self):
        sample_text = "This document is about UPSC CSE history syllabus of India."
        meta = MetadataExtractor.extract_basic_metadata("dummy.txt", sample_text)
        self.assertIn("UPSC CSE", meta["exam_targets"])
        self.assertEqual(meta["gs_paper"], "GS 1")
        self.assertEqual(meta["language"], "English")

    def test_document_validator(self):
        valid_payload = {
            "raw_text": "Sample text",
            "tables": "",
            "metadata": {
                "source_file": "dummy.txt",
                "file_name": "dummy.txt",
                "word_count": 2,
                "gs_paper": "GS 1",
                "language": "English"
            },
            "chunks": [
                {
                    "text": "Chunk text",
                    "metadata": {
                        "heading_context": "Root",
                        "page": 1
                    }
                }
            ]
        }
        is_valid = DocumentValidator.validate_processed_document(valid_payload)
        self.assertTrue(is_valid)

if __name__ == "__main__":
    unittest.main()
