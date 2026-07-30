from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from .bounding_box import BoundingBox as BBoxType
from .enums import ObjectType


class BaseParsedObject(BaseModel):
    ObjectID: str = Field(..., description="UUID of this object")
    ObjectType: ObjectType
    ParentID: str | None = Field(None, description="UUID of the parent object")
    PDF_ID: str = Field(..., description="Global SHA256 of the source PDF")
    PageNumber: int
    BoundingBox: BBoxType | None = None
    Confidence: float = Field(ge=0.0, le=1.0)
    ParserVersion: int
    CreatedAt: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    Metadata: dict[str, Any] = Field(default_factory=dict)
