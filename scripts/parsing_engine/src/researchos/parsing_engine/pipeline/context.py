from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from ..models import ParseManifestRecord
from ..objects import BaseParsedObject


class ParseContext(BaseModel):
    """Immutable-like state container passed through the pipeline stages."""
    PDF_ID: str
    ParserVersion: int
    InputPath: Path
    WorkingDirectory: Path
    
    CurrentStage: str = ""
    Manifest: ParseManifestRecord | None = None
    IntermediateObjects: list[BaseParsedObject] = Field(default_factory=list)
    
    Metrics: dict[str, Any] = Field(default_factory=dict)
    Warnings: list[str] = Field(default_factory=list)
    Errors: list[str] = Field(default_factory=list)
    Timing: dict[str, float] = Field(default_factory=dict)
    
    Confidence: float = 1.0
    Flags: dict[str, bool] = Field(default_factory=dict)

    def add_timing(self, stage: str, duration: float):
        self.Timing[stage] = duration
        
    def add_warning(self, warning: str):
        self.Warnings.append(warning)
        
    def add_error(self, error: str):
        self.Errors.append(error)
