from datetime import datetime

from pydantic import BaseModel, Field


class EngineExecutionRecord(BaseModel):
    EngineName: str
    Status: str
    RuntimeSeconds: float
    MemoryDeltaMB: float
    PeakMemoryMB: float
    OutputPaths: list[str] = Field(default_factory=list)
    Errors: list[str] = Field(default_factory=list)
    
class UnifiedExecutionManifest(BaseModel):
    RunID: str
    StartTime: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    EndTime: str = ""
    TotalRuntimeSeconds: float = 0.0
    PeakMemoryMB: float = 0.0
    TotalStorageMB: float = 0.0
    EngineRecords: list[EngineExecutionRecord] = Field(default_factory=list)
    SystemStatus: str = "IN_PROGRESS"
