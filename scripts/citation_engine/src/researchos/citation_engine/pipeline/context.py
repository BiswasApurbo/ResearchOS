from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.citation_engine.citation.models import (
    CitationGraphEdge,
    FormattedCitation,
)


class CitationContext(BaseModel):
    # Inputs
    MetadataCSVPath: Path | None = None
    EvidenceParquetPaths: list[Path] = Field(default_factory=list)
    EntityParquetPath: Path | None = None
    GraphEdgesPath: Path | None = None
    SynthesisSectionsPath: Path | None = None
    
    # Internal State
    RawMetadata: list[dict] = Field(default_factory=list)
    RawEvidence: list[dict] = Field(default_factory=list)
    NormalizedAuthors: dict[str, str] = Field(default_factory=dict)
    ResolvedPapers: dict[str, dict] = Field(default_factory=dict) # DOI/Key -> Paper Data
    
    # Outputs
    Citations: list[FormattedCitation] = Field(default_factory=list)
    CitationGraph: list[CitationGraphEdge] = Field(default_factory=list)
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
