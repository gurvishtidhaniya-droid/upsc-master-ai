import os
import sys
import time
import re
import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Tuple

# Add root folder to sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from backend.rag.orchestrator import RAGOrchestrator
from backend.vector_database.metadata_store import MetadataStore
from settings import logger

# File extensions to monitor
SUPPORTED_EXTS = {".pdf", ".docx", ".pptx", ".txt", ".md", ".markdown", ".csv", ".xlsx"}

# Runtime and generated-data folders must never be treated as source material.
# Scanning the project root makes the indexer useful for the whole workspace,
# while this allow-list keeps its results stable across runs.
EXCLUDED_DIRS = {
    ".git", ".venv", ".pytest_cache", "__pycache__", "CACHE", "INDEX",
    "VECTOR_DATABASE", "VECTOR_DATABASE_TEST",
}

class SQLiteRegistry:
    """
    Manages a persistent SQLite database registry to track the state, modification time,
    and hash of indexed book files.
    """
    def __init__(self, db_path: str = r"D:\upsc master project\INDEX\books_indexing_registry.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.create_table()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS file_registry (
                file_path TEXT PRIMARY KEY,
                last_modified REAL,
                file_hash TEXT,
                status TEXT,
                timestamp TEXT
            )
        """)
        self.conn.commit()

    def get_file_record(self, file_path: str) -> dict:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT last_modified, file_hash, status, timestamp FROM file_registry WHERE file_path = ?", 
            (file_path,)
        )
        row = cursor.fetchone()
        if row:
            return {
                "last_modified": row[0],
                "file_hash": row[1],
                "status": row[2],
                "timestamp": row[3]
            }
        return None

    def update_file(self, file_path: str, last_modified: float, file_hash: str, status: str):
        cursor = self.conn.cursor()
        timestamp = datetime.utcnow().isoformat()
        cursor.execute("""
            INSERT INTO file_registry (file_path, last_modified, file_hash, status, timestamp)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(file_path) DO UPDATE SET
                last_modified = excluded.last_modified,
                file_hash = excluded.file_hash,
                status = excluded.status,
                timestamp = excluded.timestamp
        """, (file_path, last_modified, file_hash, status, timestamp))
        self.conn.commit()

    def delete_file(self, file_path: str):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM file_registry WHERE file_path = ?", (file_path,))
        self.conn.commit()

    def get_all_records(self) -> dict:
        cursor = self.conn.cursor()
        cursor.execute("SELECT file_path, last_modified, file_hash, status, timestamp FROM file_registry")
        rows = cursor.fetchall()
        return {
            row[0]: {
                "last_modified": row[1],
                "file_hash": row[2],
                "status": row[3],
                "timestamp": row[4]
            }
            for row in rows
        }

    def close(self):
        self.conn.close()


def get_book_series(filename: str) -> str:
    """
    Extracts a base book series name by stripping years, months, transient suffixes, and extension.
    Example: 'Vision IAS PT 365 2025.pdf' -> 'vision ias pt 365'
    """
    name, _ = os.path.splitext(filename)
    name_lower = name.lower()
    
    # Remove years: 2020-2035
    # ``\b`` does not split an underscore from a digit, so filenames such as
    # ``Budget_2026`` previously kept their edition in the series name.
    name_lower = re.sub(r'(?<!\d)20[23]\d(?!\d)', '', name_lower)
    
    # Remove months (full and short abbreviations)
    months_pattern = r'\b(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)\b'
    name_lower = re.sub(months_pattern, '', name_lower)
    
    # Remove standard edition/version words
    name_lower = re.sub(r'\b(edition|monthly|update|updates|class|special|copy|final|draft|special class)\b', '', name_lower)
    
    # Clean up multiple spaces, special characters, and strip
    name_clean = re.sub(r'[\s_\-\(\)\{\}\[\]\.,]+', ' ', name_lower).strip()
    
    if not name_clean:
        name_clean = name.lower().strip()
        
    return name_clean


def get_edition_key(filename: str, filepath: str) -> Tuple[int, int, float]:
    """
    Constructs a sorting key representing the edition version of a file.
    Uses year, month, and file modification time to determine the latest file.
    """
    # 1. Parse Year
    year_match = re.search(r'(?<!\d)(20[23]\d)(?!\d)', filename)
    year = int(year_match.group(1)) if year_match else 0
    
    # 2. Parse Month
    months = {
        "january": 1, "jan": 1,
        "february": 2, "feb": 2,
        "march": 3, "mar": 3,
        "april": 4, "apr": 4,
        "may": 5,
        "june": 6, "jun": 6,
        "july": 7, "jul": 7,
        "august": 8, "aug": 8,
        "september": 9, "sep": 9,
        "october": 10, "oct": 10,
        "november": 11, "nov": 11,
        "december": 12, "dec": 12
    }
    month_val = 0
    filename_lower = filename.lower()
    for m_name, m_val in months.items():
        pattern = r'\b' + re.escape(m_name) + r'\b'
        if re.search(pattern, filename_lower):
            month_val = max(month_val, m_val)
            
    # 3. File modification time
    try:
        mtime = os.path.getmtime(filepath)
    except Exception:
        mtime = 0.0
        
    return (year, month_val, mtime)


def clean_from_json_registry(orchestrator: RAGOrchestrator, file_path: str):
    """
    Safely removes a file from the orchestrator's internal JSON registry to maintain consistency.
    """
    try:
        manager = orchestrator.index_manager
        if file_path in manager.registry.get("files", {}):
            manager.registry["files"].pop(file_path, None)
            manager._save_registry()
            logger.info(f"Successfully removed {file_path} from JSON registry.")
    except Exception as e:
        logger.error(f"Failed to remove {file_path} from JSON registry: {str(e)}")


def run_bulk_indexing():
    logger.info("Initializing UPSC Master Platform Optimized Bulk Indexer...")
    start_time = time.time()
    
    # Scan all source documents in the project, excluding runtime/output folders.
    project_root = os.path.abspath(r"D:\upsc master project")

    orchestrator = RAGOrchestrator()
    registry = SQLiteRegistry()
    
    # 1. Scan project documents recursively
    scanned_files = []
    logger.info(f"Scanning supported documents under: {project_root}")
    for root, dirs, files in os.walk(project_root):
        dirs[:] = [directory for directory in dirs if directory not in EXCLUDED_DIRS]
        for file in files:
            # Microsoft Office creates these transient lock files while a
            # document is open. They are not source documents and cannot be
            # parsed reliably.
            if file.startswith("~$"):
                continue
            ext = os.path.splitext(file)[1].lower()
            if ext in SUPPORTED_EXTS:
                scanned_files.append(os.path.join(root, file))

    total_files_found = len(scanned_files)
    logger.info(f"Scan complete. Found {total_files_found} supported documents.")

    # 2. Group files by series base name and determine latest editions
    grouped_series: Dict[str, List[str]] = {}
    for file_path in scanned_files:
        filename = os.path.basename(file_path)
        
        # Skip Laxmikanth 6th Edition if explicitly requested
        if "Laxmikanth 6th Edition" in filename:
            logger.info(f"Skipping blacklisted file: {filename}")
            continue
            
        # Editions can only supersede another file in the same folder. A
        # project-wide filename key would wrongly delete unrelated documents
        # named alike in separate subject folders.
        base_series = (os.path.dirname(file_path).lower(), get_book_series(filename))
        if base_series not in grouped_series:
            grouped_series[base_series] = []
        grouped_series[base_series].append(file_path)

    latest_files = []
    older_editions = []
    newly_superseded_editions = set()

    for series_name, files in grouped_series.items():
        if len(files) == 1:
            latest_files.append(files[0])
        else:
            # Sort files in group: highest edition key is first (latest)
            sorted_files = sorted(
                files, 
                key=lambda fp: get_edition_key(os.path.basename(fp), fp), 
                reverse=True
            )
            latest_files.append(sorted_files[0])
            older_editions.extend(sorted_files[1:])
            # The immediately preceding edition is the one newly replaced by
            # this run's selected latest edition.  Older files are still
            # cleaned below, but are not repeatedly reported as new deletes.
            newly_superseded_editions.add(sorted_files[1])

    # 3. Clean up deleted old editions from ChromaDB and Registries
    deleted_old_editions = []
    for old_path in older_editions:
        filename = os.path.basename(old_path)
        logger.info(f"Removing old edition from system: {filename}")
        try:
            # Delete vectors from ChromaDB
            orchestrator.vector_store.delete_by_source(old_path)
            # Remove from SQLite and JSON registries
            registry.delete_file(old_path)
            clean_from_json_registry(orchestrator, old_path)
            if old_path in newly_superseded_editions:
                deleted_old_editions.append(old_path)
        except Exception as e:
            logger.error(f"Failed to clear old edition {filename}: {str(e)}")

    # 4. Detect and clear missing (deleted from disk) files
    missing_files_cleaned = []
    scanned_set = set(scanned_files)
    all_registered = registry.get_all_records()
    for reg_path in all_registered.keys():
        if reg_path not in scanned_set:
            filename = os.path.basename(reg_path)
            logger.info(f"Clearing records for file deleted from disk: {filename}")
            try:
                orchestrator.vector_store.delete_by_source(reg_path)
                registry.delete_file(reg_path)
                clean_from_json_registry(orchestrator, reg_path)
                missing_files_cleaned.append(reg_path)
            except Exception as e:
                logger.error(f"Failed to clear missing file {filename}: {str(e)}")

    # 5. Process the latest files incrementally
    new_files_indexed = []
    updated_files_reindexed = []
    skipped_files = []
    failed_files = []
    chunks_created = 0
    total_pages = 0
    total_books = len(latest_files)
    subjects_indexed = set()

    for file_path in latest_files:
        filename = os.path.basename(file_path)
        
        # Determine subjects / book categories
        dummy_meta = MetadataStore.validate_and_format({"source_file": file_path})
        subject = dummy_meta.get("subject", "General")
        subjects_indexed.add(subject)

        # Get file stats
        try:
            current_mtime = os.path.getmtime(file_path)
            current_hash = orchestrator.get_file_hash(file_path)
        except Exception as e:
            logger.error(f"Failed to get file stats for {filename}: {str(e)}")
            failed_files.append({"file": file_path, "error": f"Stats error: {str(e)}"})
            continue

        # Look up in SQLite Registry
        record = registry.get_file_record(file_path)
        
        if record and record["status"] == "indexed" and record["last_modified"] == current_mtime and record["file_hash"] == current_hash:
            logger.info(f"Skipping unchanged file: {filename}")
            skipped_files.append(file_path)
        else:
            if record:
                logger.info(f"Updating modified file: {filename}")
                # Clear old vectors before re-indexing to avoid duplicate chunks
                orchestrator.vector_store.delete_by_source(file_path)
                is_update = True
            else:
                logger.info(f"Indexing new file: {filename}")
                is_update = False
            
            # Ingest file
            registry.update_file(file_path, current_mtime, current_hash, "indexing")
            success = orchestrator.ingest_document(file_path)
            
            if success:
                registry.update_file(file_path, current_mtime, current_hash, "indexed")
                chunks_created += getattr(orchestrator, "last_ingested_chunk_count", 0)
                if is_update:
                    updated_files_reindexed.append(file_path)
                else:
                    new_files_indexed.append(file_path)
            else:
                registry.update_file(file_path, current_mtime, current_hash, "failed")
                failed_files.append({"file": file_path, "error": "Ingestion failed. See platform logs."})

        # Calculate pages count
        if file_path.lower().endswith('.pdf'):
            try:
                import fitz
                doc = fitz.open(file_path)
                total_pages += len(doc)
                doc.close()
            except Exception:
                total_pages += 1
        else:
            total_pages += 1

    # 6. Rebuild/sync BM25 Index
    logger.info("Synchronizing BM25 Search Index with ChromaDB...")
    if hasattr(orchestrator.retrieval_engine.hybrid_search, "_update_bm25_index"):
        orchestrator.retrieval_engine.hybrid_search._update_bm25_index()

    # Get total chunk count from ChromaDB
    total_chunks = 0
    try:
        if orchestrator.vector_store.collection:
            collection_data = orchestrator.vector_store.collection.get()
            total_chunks = len(collection_data["ids"]) if collection_data and "ids" in collection_data else 0
    except Exception as e:
        logger.error(f"Failed to query ChromaDB collection: {str(e)}")

    processing_time = time.time() - start_time
    registry.close()

    # 7. Write INDEX_REPORT.md
    report_path = r"D:\upsc master project\INDEX_REPORT.md"
    try:
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("# Indexing Report: UPSC Knowledge Engine\n\n")
            f.write(f"- **Total Files Found**: {total_files_found}\n")
            f.write(f"- **Eligible Latest Files**: {total_books}\n")
            f.write(f"- **Total Pages**: {total_pages}\n")
            f.write(f"- **Total Chunks Created This Run**: {chunks_created}\n")
            f.write(f"- **Total Unique Chunks Available**: {total_chunks}\n")
            f.write(f"- **Total Time Taken**: {processing_time:.2f} seconds\n\n")
            
            f.write("## Execution Summary\n")
            f.write(f"- **Files Indexed**: {len(new_files_indexed) + len(updated_files_reindexed)}\n")
            f.write(f"- New Files Indexed: {len(new_files_indexed)}\n")
            f.write(f"- Updated Files Re-Indexed: {len(updated_files_reindexed)}\n")
            f.write(f"- **Files Skipped (Unchanged)**: {len(skipped_files)}\n")
            f.write(f"- Deleted Old Editions: {len(deleted_old_editions)}\n")
            f.write(f"- **Files Failed**: {len(failed_files)}\n")
            if missing_files_cleaned:
                f.write(f"- Orphaned Files Removed: {len(missing_files_cleaned)}\n")
            f.write("\n")

            f.write("## Indexed Subjects\n")
            for sub in sorted(subjects_indexed):
                f.write(f"- {sub}\n")
            f.write("\n")

            if new_files_indexed:
                f.write("## New Files Indexed\n")
                for path in new_files_indexed:
                    f.write(f"- `{os.path.basename(path)}`\n")
                f.write("\n")

            if updated_files_reindexed:
                f.write("## Updated Files Re-Indexed\n")
                for path in updated_files_reindexed:
                    f.write(f"- `{os.path.basename(path)}`\n")
                f.write("\n")

            if deleted_old_editions:
                f.write("## Deleted Old Book Editions\n")
                for path in deleted_old_editions:
                    f.write(f"- `{os.path.basename(path)}` (Superseeded by newer edition)\n")
                f.write("\n")

            if failed_files:
                f.write("## Failed Files Details\n")
                for item in failed_files:
                    f.write(f"- `{os.path.basename(item['file'])}`: {item['error']}\n")
                f.write("\n")
                
        logger.info(f"Generated indexing report at {report_path}")
    except Exception as e:
        logger.error(f"Failed to generate INDEX_REPORT.md: {str(e)}")

    print("INDEXING COMPLETED SUCCESSFULLY.")

if __name__ == "__main__":
    run_bulk_indexing()
