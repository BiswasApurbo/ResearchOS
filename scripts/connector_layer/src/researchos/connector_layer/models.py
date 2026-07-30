from typing import Any

from pydantic import BaseModel, Field


class SearchContext(BaseModel):
    query: str
    year_start: int | None = None
    year_end: int | None = None
    max_results_per_source: int = 1000

class UnifiedPaperRecord(BaseModel):
    """Strict 18-field mapping compliant with PaperMetadata.csv"""
    source_payload: dict[str, Any] = Field(default_factory=dict)
    GlobalID: str
    DOI: str = ""
    Title: str = ""
    Authors: str = ""
    Year: str = ""
    Venue: str = ""
    Publisher: str = ""
    DatabaseSource: str = ""
    URL: str = ""
    PDFStatus: str = "Missing"
    Language: str = "EN"
    Keywords: str = ""
    CitationCount: int = 0
    Abstract: str = ""
    ResearchDomain: str = ""
    ReviewRelevanceScore: str = ""
    ScreeningStatus: str = "Unscreened"
    DuplicateStatus: str = "Unique"
    Notes: str = ""
    
    # Provenance fields (Rule 2 & 3)
    Provenance_OpenAlexId: str = ""
    Provenance_S2Id: str = ""
    Provenance_ArxivId: str = ""
    Provenance_Connector: str = ""
    Provenance_Timestamp: str = ""
    Provenance_APIVersion: str = ""
    Provenance_PayloadHash: str = ""
