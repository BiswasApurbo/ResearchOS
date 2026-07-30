from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from .schema import NodeType


class GraphNode(BaseModel):
    NodeID: str
    NodeType: NodeType
    Created: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    Version: int
    SourceIDs: list[str] = Field(default_factory=list)
    Confidence: float = 1.0
    Attributes: dict[str, Any] = Field(default_factory=dict)
