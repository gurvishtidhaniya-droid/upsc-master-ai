import os
import sys
import unittest
import shutil
import sqlite3
import time

# Add root folder to sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.scripts.bulk_indexer import SQLiteRegistry, get_book_series, get_edition_key, run_bulk_indexing
from backend.rag.orchestrator import RAGOrchestrator

class TestBulkIndexer(unittest.TestCase):
    def setUp(self):
        self.books_dir = os.path.abspath(r"D:\upsc master project\books")
        self.test_books_dir = os.path.abspath(r"D:\upsc master project\books_test_backup")
        
        # Clean up any leftover backup from aborted previous runs to avoid shutil conflicts
        if os.path.exists(self.test_books_dir):
            shutil.rmtree(self.test_books_dir, ignore_errors=True)
            
        # Backup books if exists
        if os.path.exists(self.books_dir):
            shutil.move(self.books_dir, self.test_books_dir)
            
        os.makedirs(self.books_dir, exist_ok=True)
        
        # Override settings for testing to prevent HNSW corruption and isolate tests
        from config import settings
        self.original_chroma_path = settings.CHROMA_DB_PATH
        self.test_chroma_path = os.path.abspath(r"D:\upsc master project\VECTOR_DATABASE_TEST")
        if os.path.exists(self.test_chroma_path):
            shutil.rmtree(self.test_chroma_path, ignore_errors=True)
        settings.CHROMA_DB_PATH = self.test_chroma_path
        
        self.orchestrator = RAGOrchestrator()
        
    def tearDown(self):
        # Restore backup
        if os.path.exists(self.books_dir):
            shutil.rmtree(self.books_dir, ignore_errors=True)
        if os.path.exists(self.test_books_dir):
            shutil.move(self.test_books_dir, self.books_dir)
            
        # Clean registry DB
        db_path = os.path.abspath(r"D:\upsc master project\INDEX\books_indexing_registry.db")
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except Exception:
                pass

        # Restore settings
        from config import settings
        settings.CHROMA_DB_PATH = self.original_chroma_path
        
        # Clean test ChromaDB
        if os.path.exists(self.test_chroma_path):
            shutil.rmtree(self.test_chroma_path, ignore_errors=True)

    def test_get_book_series(self):
        self.assertEqual(get_book_series("Vision 2026.pdf"), "vision")
        self.assertEqual(get_book_series("Vision IAS PT 365 2025.pdf"), "vision ias pt 365")
        self.assertEqual(get_book_series("Ghatna Chakra Monthly September 2025.pdf"), "ghatna chakra")
        self.assertEqual(get_book_series("Haryana Budget _2026 Special Class .pdf"), "haryana budget")

    def test_edition_replacement_and_incremental(self):
        # 1. Create a 2025 edition and a 2026 edition of the same book
        book_2025 = os.path.join(self.books_dir, "UPSC Guide 2025.txt")
        book_2026 = os.path.join(self.books_dir, "UPSC Guide 2026.txt")
        
        with open(book_2025, "w", encoding="utf-8") as f:
            f.write("This is the 2025 version of the UPSC Guide.")
        with open(book_2026, "w", encoding="utf-8") as f:
            f.write("This is the 2026 version of the UPSC Guide. It is newer.")
            
        # Run indexing
        run_bulk_indexing()
        
        # Open registry to verify
        registry = SQLiteRegistry()
        records = registry.get_all_records()
        
        # The 2026 version should be indexed, and 2025 should be skipped (and not in registry as indexed)
        self.assertIn(book_2026, records)
        self.assertEqual(records[book_2026]["status"], "indexed")
        self.assertNotIn(book_2025, records)
        
        # 2. Re-run indexing. The file should be skipped as unchanged.
        # Check generated INDEX_REPORT.md
        report_path = os.path.abspath(r"D:\upsc master project\INDEX_REPORT.md")
        self.assertTrue(os.path.exists(report_path))
        with open(report_path, "r", encoding="utf-8") as f:
            report_content = f.read()
        self.assertIn("New Files Indexed: 1", report_content)
        self.assertIn("Skipped (Unchanged) Files: 0", report_content)
        
        # Run again
        run_bulk_indexing()
        with open(report_path, "r", encoding="utf-8") as f:
            report_content2 = f.read()
        self.assertIn("New Files Indexed: 0", report_content2)
        self.assertIn("Skipped (Unchanged) Files: 1", report_content2)
        
        # 3. Modify 2026 version. It should be re-indexed.
        time.sleep(1.0) # Ensure mtime is different
        with open(book_2026, "w", encoding="utf-8") as f:
            f.write("This is the 2026 version of the UPSC Guide. It has been edited recently.")
            
        run_bulk_indexing()
        with open(report_path, "r", encoding="utf-8") as f:
            report_content3 = f.read()
        self.assertIn("Updated Files Re-Indexed: 1", report_content3)
        self.assertIn("Skipped (Unchanged) Files: 0", report_content3)
        
        # 4. Add a newer 2027 edition. 2026 should be deleted from ChromaDB and registry.
        book_2027 = os.path.join(self.books_dir, "UPSC Guide 2027.txt")
        with open(book_2027, "w", encoding="utf-8") as f:
            f.write("This is the 2027 version of the UPSC Guide. The latest and greatest.")
            
        run_bulk_indexing()
        records_after = registry.get_all_records()
        
        self.assertIn(book_2027, records_after)
        self.assertEqual(records_after[book_2027]["status"], "indexed")
        # 2026 should not be indexed anymore
        self.assertNotIn(book_2026, records_after)
        
        with open(report_path, "r", encoding="utf-8") as f:
            report_content4 = f.read()
        self.assertIn("Deleted Old Editions: 1", report_content4)
        self.assertIn("New Files Indexed: 1", report_content4)
        
        registry.close()

if __name__ == "__main__":
    unittest.main()
