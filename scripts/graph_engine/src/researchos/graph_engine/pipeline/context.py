from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.graph_engine.graph.graph import KnowledgeGraph


class GraphContext(BaseModel):
    # Input paths for loading
    EntityParquetPath: Path
    EvidenceParquetPaths: list[Path]
    
    # In-memory graph
    Graph: Any = Field(default_factory=KnowledgeGraph) # Store instance
    
    # Internal metrics
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    # Loaded raw data (for builder stages)
    RawEntities: list[dict] = Field(default_factory=list)
    RawEvidence: list[dict] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
