from typing import Any

from pydantic import Field
from researchos.parsing_engine.objects.base import BaseParsedObject
from researchos.parsing_engine.objects.enums import EvidenceType, ObjectType


class Evidence(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.EVIDENCE
    SourceObjectID: str
    SectionName: str | None = None
    EvidenceType: EvidenceType
    EvidenceText: str
    NormalizedValue: str | None = None
    ExtractionMethod: str
    ExtractorVersion: int
    ParentEvidence: str | None = None
    CitationPointer: str | None = None
    PageNumber: int = 1
    BoundingBox: list | None = None
    Status: str = "EXTRACTED"
    Metadata: dict[str, Any] = Field(default_factory=dict)
