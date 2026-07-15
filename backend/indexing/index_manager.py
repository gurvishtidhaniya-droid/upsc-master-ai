import json
import os
from typing import Dict, Any, List
from settings import logger

class IndexManager:
    """
    Tracks and persists the indexing status of files in the workspace (processed, failed, pending).
    """

    def __init__(self, tracking_file: str = "d:/upsc master project/INDEX/indexing_registry.json"):
        self.tracking_file = tracking_file
        self.registry = {}
        self._load_registry()

    def _load_registry(self) -> None:
        try:
            os.makedirs(os.path.dirname(self.tracking_file), exist_ok=True)
            if os.path.exists(self.tracking_file):
                with open(self.tracking_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        self.registry = json.loads(content)
                    else:
                        self.registry = {"files": {}}
                        self._save_registry()
            else:
                self.registry = {"files": {}}
                self._save_registry()
        except Exception as e:
            logger.error(f"Error loading indexing registry: {str(e)}. Re-initializing tracking file.")
            self.registry = {"files": {}}
            self._save_registry()

    def _save_registry(self) -> None:
        try:
            with open(self.tracking_file, 'w', encoding='utf-8') as f:
                json.dump(self.registry, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving indexing registry: {str(e)}")

    def is_file_indexed(self, file_path: str, current_hash: str) -> bool:
        file_entry = self.registry.get("files", {}).get(file_path)
        if file_entry and file_entry.get("status") == "indexed":
            # Check if file has changed
            return file_entry.get("hash") == current_hash
        return False

    def update_status(self, file_path: str, status: str, file_hash: str, error_msg: str = None) -> None:
        self.registry["files"][file_path] = {
            "status": status,
            "hash": file_hash,
            "error": error_msg,
            "timestamp": str(self._get_timestamp())
        }
        self._save_registry()

    def get_all_indexed_files(self) -> List[str]:
        return [path for path, entry in self.registry.get("files", {}).items() if entry.get("status") == "indexed"]

    @staticmethod
    def _get_timestamp() -> str:
        from datetime import datetime
        return datetime.utcnow().isoformat()
