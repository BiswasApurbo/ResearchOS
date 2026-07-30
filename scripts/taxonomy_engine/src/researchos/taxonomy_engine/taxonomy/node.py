
from pydantic import BaseModel, Field

from .schema import TaxonomyNodeType


class TaxonomyNode(BaseModel):
    TaxonomyID: str
    Name: str
    NodeType: TaxonomyNodeType = TaxonomyNodeType.CATEGORY
    Level: int = 0
    ParentID: str | None = None
    SupportingEntityIDs: list[str] = Field(default_factory=list)
    SupportingEvidenceIDs: list[str] = Field(default_factory=list)
    Confidence: float = 1.0
