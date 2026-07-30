from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.contradiction_engine.contradiction.models import (
    AgreementRecord,
    ConflictCluster,
    ConflictRecord,
)


class ContradictionContext(BaseModel):
    # Inputs
    EvidenceParquetPaths: list[Path]
    EntityParquetPath: Path
    GraphEdgesPath: Path
    
    # Internal state
    RawEvidence: list[dict] = Field(default_factory=list)
    RawEntities: list[dict] = Field(default_factory=list)
    RawGraphEdges: list[dict] = Field(default_factory=list)
    
    # Mappings
    EvidenceMap: dict[str, dict] = Field(default_factory=dict)
    
    # Outputs
    Contradictions: list[ConflictRecord] = Field(default_factory=list)
    Agreements: list[AgreementRecord] = Field(default_factory=list)
    Clusters: list[ConflictCluster] = Field(default_factory=list)
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
