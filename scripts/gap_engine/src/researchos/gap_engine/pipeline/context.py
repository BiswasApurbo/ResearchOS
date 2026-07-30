from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.gap_engine.gap.models import (
    FutureWorkRecord,
    GapRecord,
    OpportunityRecord,
    TrendRecord,
)


class GapContext(BaseModel):
    # Inputs
    EvidenceParquetPaths: list[Path]
    EntityParquetPath: Path
    GraphEdgesPath: Path
    TaxonomyNodesPath: Path
    
    # Internal state
    RawEvidence: list[dict] = Field(default_factory=list)
    RawEntities: list[dict] = Field(default_factory=list)
    RawGraphEdges: list[dict] = Field(default_factory=list)
    RawTaxonomyNodes: list[dict] = Field(default_factory=list)
    
    # Mappings
    EvidenceMap: dict[str, dict] = Field(default_factory=dict)
    
    # Outputs
    Trends: list[TrendRecord] = Field(default_factory=list)
    Gaps: list[GapRecord] = Field(default_factory=list)
    Opportunities: list[OpportunityRecord] = Field(default_factory=list)
    FutureWorks: list[FutureWorkRecord] = Field(default_factory=list)
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
