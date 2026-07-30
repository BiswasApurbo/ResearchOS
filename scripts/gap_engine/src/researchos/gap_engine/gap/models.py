from datetime import datetime

from pydantic import BaseModel, Field

from .schema import GapType, OpportunityType, TrendType


class Provenance(BaseModel):
    PDF_ID: str
    EvidenceID: str
    EntityID: str
    TaxonomyNode: str | None = None
    GraphNode: str | None = None

class TrendRecord(BaseModel):
    TrendID: str
    CanonicalEntityID: str
    TrendType: TrendType
    FrequencyCount: int
    GrowthRate: float
    Timestamps: list[str]
    ProvenanceList: list[Provenance]
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

class GapRecord(BaseModel):
    GapID: str
    CanonicalEntityID: str
    GapType: GapType
    Description: str
    RelatedEntities: list[str]
    ProvenanceList: list[Provenance]
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

class OpportunityRecord(BaseModel):
    OpportunityID: str
    CanonicalEntityID: str
    OpportunityType: OpportunityType
    Description: str
    ProvenanceList: list[Provenance]
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

class FutureWorkRecord(BaseModel):
    FutureWorkID: str
    CanonicalEntityID: str
    Description: str
    ProvenanceList: list[Provenance]
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
