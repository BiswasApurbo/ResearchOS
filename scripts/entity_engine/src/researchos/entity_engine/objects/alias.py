
from researchos.entity_engine.objects.canonical_entity import EntityBase


class AliasLedgerRecord(EntityBase):
    ObjectType: str = "AliasLedger"
    CanonicalEntityID: str
    AliasText: str
    SourceEvidenceID: str
    SentenceID: str | None = None
    Status: str = "RESOLVED"
    Confidence: float = 1.0
