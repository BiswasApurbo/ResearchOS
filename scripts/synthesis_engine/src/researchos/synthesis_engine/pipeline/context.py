from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.synthesis_engine.synthesis.models import (
    ComparisonTableRecord,
    ConsensusRecord,
    EvidenceChainRecord,
    ResearchNarrativeBlock,
    SynthesisSection,
)


class SynthesisContext(BaseModel):
    # Inputs
    EvidenceParquetPaths: list[Path] = Field(default_factory=list)
    EntityParquetPath: Path | None = None
    GraphEdgesPath: Path | None = None
    TaxonomyNodesPath: Path | None = None
    ContradictionPath: Path | None = None
    GapPath: Path | None = None
    
    # Internal state
    RawEvidence: list[dict] = Field(default_factory=list)
    RawEntities: list[dict] = Field(default_factory=list)
    RawGraphEdges: list[dict] = Field(default_factory=list)
    RawTaxonomyNodes: list[dict] = Field(default_factory=list)
    RawContradictions: list[dict] = Field(default_factory=list)
    RawGaps: list[dict] = Field(default_factory=list)
    
    # Mappings
    EvidenceMap: dict[str, dict] = Field(default_factory=dict)
    EntityMap: dict[str, dict] = Field(default_factory=dict)
    ThemeMap: dict[str, list[dict]] = Field(default_factory=dict) # Theme -> List of Entity Records
    
    # Outputs
    SynthesisSections: list[SynthesisSection] = Field(default_factory=list)
    ConsensusRecords: list[ConsensusRecord] = Field(default_factory=list)
    ComparisonTables: list[ComparisonTableRecord] = Field(default_factory=list)
    ResearchNarratives: list[ResearchNarrativeBlock] = Field(default_factory=list)
    EvidenceChains: list[EvidenceChainRecord] = Field(default_factory=list)
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
