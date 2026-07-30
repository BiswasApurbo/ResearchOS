from datetime import datetime

from pydantic import BaseModel, Field

from .schema import EdgeType


class GraphEdge(BaseModel):
    EdgeID: str
    EdgeType: EdgeType
    SourceNode: str
    TargetNode: str
    EvidenceIDs: list[str]
    Confidence: float = 1.0
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
