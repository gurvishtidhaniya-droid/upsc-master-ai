from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseRetriever(ABC):
    """
    Abstract Base Class for retrieval services.
    """

    @abstractmethod
    def retrieve(self, query_text: str, n_results: int = 20, filter_dict: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        pass
