from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.taxonomy_engine.taxonomy.hierarchy import TaxonomyHierarchy


class TaxonomyContext(BaseModel):
    # Inputs
    GraphNodesPath: Path
    GraphEdgesPath: Path
    EntityParquetPath: Path
    
    # Internal loaded data
    RawGraphNodes: list[dict] = Field(default_factory=list)
    RawGraphEdges: list[dict] = Field(default_factory=list)
    RawEntities: list[dict] = Field(default_factory=list)
    
    # Target
    Hierarchy: Any = Field(default_factory=TaxonomyHierarchy)
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
