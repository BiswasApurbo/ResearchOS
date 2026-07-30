from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.reviewer_engine.reviewer.models import (
    CoverageRecord,
    ReviewIssue,
    ReviewScore,
    RevisionSuggestion,
    UnsupportedClaim,
)


class ReviewerContext(BaseModel):
    # Inputs
    WritingOutputDir: Path | None = None
    CitationOutputDir: Path | None = None
    EvidencePath: Path | None = None
    EntityPath: Path | None = None
    
    # Internal State
    DraftContent: str = ""
    Sections: dict[str, str] = Field(default_factory=dict)
    Citations: list[dict] = Field(default_factory=list)
    Evidence: list[dict] = Field(default_factory=list)
    Entities: list[dict] = Field(default_factory=list)
    
    # QA Outputs
    Issues: list[ReviewIssue] = Field(default_factory=list)
    UnsupportedClaims: list[UnsupportedClaim] = Field(default_factory=list)
    CoverageRecords: list[CoverageRecord] = Field(default_factory=list)
    Suggestions: list[RevisionSuggestion] = Field(default_factory=list)
    Score: ReviewScore | None = None
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
