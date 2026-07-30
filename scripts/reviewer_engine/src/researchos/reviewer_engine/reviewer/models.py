
from pydantic import BaseModel


class ReviewIssue(BaseModel):
    IssueType: str
    Severity: str
    Description: str
    Section: str
    ParagraphIndex: int | None = None
    Context: str | None = None

class UnsupportedClaim(BaseModel):
    ClaimType: str # "citation", "number", "entity"
    ExtractedString: str
    Section: str
    ParagraphIndex: int
    MissingFrom: str # e.g. "CanonicalEntity.parquet"

class CoverageRecord(BaseModel):
    Section: str
    ParagraphIndex: int
    ParagraphText: str
    EvidenceIDs: list[str]
    PaperIDs: list[str]
    EvidenceCount: int
    CoverageScore: float
    IsUnsupported: bool

class ReviewScore(BaseModel):
    CitationScore: float
    EvidenceScore: float
    CoverageScore: float
    ConsistencyScore: float
    StructureScore: float
    OverallScore: float

class RevisionSuggestion(BaseModel):
    Section: str
    SuggestionType: str
    Description: str
