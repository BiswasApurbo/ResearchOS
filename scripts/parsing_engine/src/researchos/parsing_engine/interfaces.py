from abc import ABC, abstractmethod
from pathlib import Path

from .models import ParseManifestRecord
from .objects import BaseParsedObject


class ITextExtractor(ABC):
    @abstractmethod
    def extract(self, pdf_path: Path) -> list[BaseParsedObject]:
        """Extracts native TextBlocks."""

class IOCRExtractor(ABC):
    @abstractmethod
    def extract(self, pdf_path: Path) -> list[BaseParsedObject]:
        """Extracts TextBlocks using OCR."""

class ILayoutDetector(ABC):
    @abstractmethod
    def detect(self, raw_objects: list[BaseParsedObject]) -> list[BaseParsedObject]:
        """Segments bounding boxes into structural elements (columns, headers)."""

class IStructureRecoverer(ABC):
    @abstractmethod
    def recover(self, laid_out_objects: list[BaseParsedObject]) -> list[BaseParsedObject]:
        """Reconstructs reading order and builds the parent-child hierarchy."""

class ITableExtractor(ABC):
    @abstractmethod
    def extract(self, pdf_path: Path, structural_objects: list[BaseParsedObject]) -> list[BaseParsedObject]:
        """Detects and parses Tables."""

class ISemanticCleaner(ABC):
    @abstractmethod
    def clean(self, objects: list[BaseParsedObject]) -> list[BaseParsedObject]:
        """Fixes ligatures, hyphenations, and artifact characters."""

class IStorageManager(ABC):
    @abstractmethod
    def save_parquet(self, pdf_id: str, objects: list[BaseParsedObject], version: int) -> str:
        """Saves objects to Parquet and returns the SHA256 checksum of the file."""
        
    @abstractmethod
    def append_manifest(self, record: ParseManifestRecord):
        """Appends the execution summary to GlobalParseManifest.csv."""
