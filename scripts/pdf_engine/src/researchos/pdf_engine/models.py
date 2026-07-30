
from pydantic import BaseModel, Field


class PDFManifestRecord(BaseModel):
    """Canonical representation of a globally stored PDF."""
    PDF_ID: str = Field(..., description="SHA256 hash of the binary")
    FileName: str
    FileSize: int
    MimeType: str
    PageCount: int
    Language: str = ""
    DownloadSource: str
    DownloadTimestamp: str
    VerificationStatus: str
    Notes: str = "{}"  # JSON blob for provenance

class ProjectReferenceRecord(BaseModel):
    """Project-local reference pointing to the global PDF_ID."""
    PAPER_ID: str = Field(..., description="GlobalID from PaperMetadata.csv")
    PDF_ID: str = Field(..., description="Global SHA256 PDF ID")
    DOI: str = ""
    RetrievalStatus: str
    Version: int = 1
