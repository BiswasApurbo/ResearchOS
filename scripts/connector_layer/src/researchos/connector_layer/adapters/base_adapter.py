from abc import ABC, abstractmethod
from typing import Any

from ..models import UnifiedPaperRecord


class BaseAdapter(ABC):
    """
    Adapter Pattern Interface.
    Responsible for normalizing raw API payloads into the UnifiedPaperRecord schema
    and injecting explicit provenance fields.
    """
    @abstractmethod
    def parse(self, raw_payloads: list[Any], fetch_timestamp: str) -> list[UnifiedPaperRecord]:
        pass
