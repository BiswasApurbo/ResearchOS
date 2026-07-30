from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field
from researchos.entity_engine.objects.enums import EntityType


class EntityBase(BaseModel):
    ObjectID: str = Field(..., description="UUID of this object")
    PDF_ID: str = Field(..., description="Global SHA256 of the source PDF")
    ParserVersion: int
    CreatedAt: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    Metadata: dict[str, Any] = Field(default_factory=dict)

class CanonicalEntity(EntityBase):
    ObjectType: str = "CanonicalEntity"
    CanonicalName: str
    EntityType: EntityType
    Aliases: list[str] = Field(default_factory=list)
    FirstSeenPDF: str
    LastSeenPDF: str
    OccurrenceCount: int = 1
    SourceEvidenceIDs: list[str] = Field(default_factory=list)
    Status: str = "CANONICAL"
