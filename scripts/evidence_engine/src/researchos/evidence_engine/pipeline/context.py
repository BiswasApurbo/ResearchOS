from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from researchos.parsing_engine.objects.base import BaseParsedObject
from researchos.parsing_engine.objects.claim_candidate import ClaimCandidate
from researchos.parsing_engine.objects.evidence import Evidence


class ExtractionContext(BaseModel):
    PDF_ID: str
    ExtractorVersion: int
    WorkingDirectory: Path
    ParsedObjects: dict[str, list[BaseParsedObject]] = Field(default_factory=dict)
    ExtractedEvidence: list[Evidence] = Field(default_factory=list)
    ExtractedCandidates: list[ClaimCandidate] = Field(default_factory=list)
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Errors: list[str] = Field(default_factory=list)
