from enum import Enum

from pydantic import BaseModel


class ParseStatus(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"

class ParseManifestRecord(BaseModel):
    """Ledger row for the GlobalParseManifest.csv"""
    PDF_ID: str
    ParserVersion: int
    Status: ParseStatus
    ParseTime: float
    Pages: int
    OCRUsed: bool
    Figures: int
    Tables: int
    Equations: int
    References: int
    Warnings: str
    Checksum: str
    FailureReason: str
    ParserHash: str
