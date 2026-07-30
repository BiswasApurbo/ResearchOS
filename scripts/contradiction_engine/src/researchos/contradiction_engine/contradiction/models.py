from datetime import datetime

from pydantic import BaseModel, Field

from .schema import ConflictType, Polarity


class Provenance(BaseModel):
    EvidenceID: str
    SentenceID: str
    ParagraphID: str
    SectionID: str
    PDF_ID: str

class ConflictRecord(BaseModel):
    ConflictID: str
    CanonicalEntityID: str
    Polarity: Polarity
    ConflictType: ConflictType
    LeftProvenance: Provenance
    RightProvenance: Provenance
    LeftClaim: str
    RightClaim: str
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

class AgreementRecord(BaseModel):
    AgreementID: str
    CanonicalEntityID: str
    Polarity: Polarity
    LeftProvenance: Provenance
    RightProvenance: Provenance
    LeftClaim: str
    RightClaim: str
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

class ConflictCluster(BaseModel):
    ClusterID: str
    CanonicalEntityID: str
    ConflictRecords: list[str] # List of ConflictIDs
    DominantPolarity: Polarity
    TotalAgreements: int
    TotalContradictions: int
