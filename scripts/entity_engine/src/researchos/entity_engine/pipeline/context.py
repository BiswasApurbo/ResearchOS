from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class ResolutionContext(BaseModel):
    # Inputs
    PDF_IDs: list[str] = Field(default_factory=list)
    WorkingDirectory: Path
    EngineVersion: int = 1
    
    # Internal State
    InputEvidence: list[dict[str, Any]] = Field(default_factory=list)
    NormalizedEntities: list[dict[str, Any]] = Field(default_factory=list)
    AliasClusters: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)
    
    # Outputs
    CanonicalEntities: list[Any] = Field(default_factory=list)
    AliasLedger: list[Any] = Field(default_factory=list)
    ReviewQueue: list[Any] = Field(default_factory=list)
    
    # Diagnostics
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True
