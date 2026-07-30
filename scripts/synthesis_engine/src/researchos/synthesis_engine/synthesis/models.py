import uuid

from pydantic import BaseModel, Field


class Provenance(BaseModel):
    PaperID: str
    EvidenceID: str
    CanonicalEntityID: str | None = None

class SynthesisSection(BaseModel):
    ObjectID: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ThemeName: str
    Problem: list[str] = Field(default_factory=list)
    Methods: list[str] = Field(default_factory=list)
    Datasets: list[str] = Field(default_factory=list)
    Models: list[str] = Field(default_factory=list)
    EvaluationMetrics: list[str] = Field(default_factory=list)
    Strengths: list[str] = Field(default_factory=list)
    Weaknesses: list[str] = Field(default_factory=list)
    Limitations: list[str] = Field(default_factory=list)
    FutureDirections: list[str] = Field(default_factory=list)
    SourceEvidenceIDs: list[str] = Field(default_factory=list)

class ConsensusRecord(BaseModel):
    ObjectID: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ThemeName: str
    Statement: str
    SupportingCount: int = 0
    ContradictingCount: int = 0
    Confidence: str  # from ConsensusLevel
    SourceEvidenceIDs: list[str] = Field(default_factory=list)

class ComparisonTableRecord(BaseModel):
    ObjectID: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ThemeName: str
    PaperID: str
    Dataset: str
    Model: str
    Accuracy: str
    Limitations: str
    SourceEvidenceIDs: list[str] = Field(default_factory=list)

class ResearchNarrativeBlock(BaseModel):
    ObjectID: str = Field(default_factory=lambda: str(uuid.uuid4()))
    OrderIndex: int
    ThemeName: str
    ParagraphText: str
    SourceEvidenceIDs: list[str] = Field(default_factory=list)

class EvidenceChainRecord(BaseModel):
    GeneratedObjectID: str
    GeneratedObjectType: str  # "SynthesisSection", "Consensus", "Narrative", "Comparison"
    PaperID: str
    EvidenceID: str
    CanonicalEntityID: str | None = None
