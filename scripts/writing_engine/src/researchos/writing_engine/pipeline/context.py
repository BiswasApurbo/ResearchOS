from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.writing_engine.writing.models import ReviewDraft


class WritingContext(BaseModel):
    # Inputs
    SynthesisSectionsPath: Path | None = None
    ResearchNarrativePath: Path | None = None
    ComparisonTablePath: Path | None = None
    ConsensusPath: Path | None = None
    CitationPath: Path | None = None
    
    # Internal State
    RawSynthesis: list[dict] = Field(default_factory=list)
    RawNarratives: list[dict] = Field(default_factory=list)
    RawComparisons: list[dict] = Field(default_factory=list)
    RawConsensus: list[dict] = Field(default_factory=list)
    RawCitations: list[dict] = Field(default_factory=list)
    CitationMap: dict[str, str] = Field(default_factory=dict) # DOI -> CitationKey
    
    # Draft Outputs
    Introduction: str = ""
    RelatedWork: str = ""
    MethodsComparison: str = ""
    ResultsComparison: str = ""
    ResearchGaps: str = ""
    Discussion: str = ""
    FutureDirections: str = ""
    Conclusion: str = ""
    
    Draft: ReviewDraft | None = None
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
