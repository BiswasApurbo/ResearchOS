from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.query_engine.query.models import (
    AnswerOutput,
    EvidenceRetrieval,
    QueryIntent,
)


class QueryContext(BaseModel):
    # Inputs
    QueryString: str = ""
    
    # Paths
    GraphPath: Path | None = None
    TaxonomyPath: Path | None = None
    EntityPath: Path | None = None
    EvidencePath: Path | None = None
    GapPath: Path | None = None
    ContradictionPath: Path | None = None
    CitationPath: Path | None = None
    WritingPath: Path | None = None
    
    # Internal State
    Intent: QueryIntent = QueryIntent.UNKNOWN
    Keywords: list[str] = Field(default_factory=list)
    ResolvedEntityIDs: list[str] = Field(default_factory=list)
    TraversedNodes: list[str] = Field(default_factory=list)
    
    RetrievedEvidence: list[EvidenceRetrieval] = Field(default_factory=list)
    
    # Outputs
    Answer: AnswerOutput | None = None
    TraceabilityReport: dict[str, Any] = Field(default_factory=dict)
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
