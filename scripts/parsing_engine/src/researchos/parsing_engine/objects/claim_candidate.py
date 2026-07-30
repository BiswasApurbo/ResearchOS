from typing import Any

from pydantic import Field
from researchos.parsing_engine.objects.base import BaseParsedObject
from researchos.parsing_engine.objects.enums import ObjectType


class ClaimCandidate(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.CLAIM_CANDIDATE
    SourceObjectID: str
    CandidateText: str
    ExtractionMethod: str
    ExtractorVersion: int
    Status: str = "CANDIDATE"
    Metadata: dict[str, Any] = Field(default_factory=dict)
