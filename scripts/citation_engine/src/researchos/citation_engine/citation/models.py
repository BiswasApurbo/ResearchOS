import uuid

from pydantic import BaseModel, Field


class FormattedCitation(BaseModel):
    ObjectID: str = Field(default_factory=lambda: str(uuid.uuid4()))
    PaperID: str
    DOI: str
    CitationKey: str
    BibTeX: str
    IEEE: str
    APA: str
    ACM: str
    Springer: str
    Elsevier: str
    SourceEvidenceIDs: list[str] = Field(default_factory=list)
    CanonicalEntityID: str | None = None

class CitationGraphEdge(BaseModel):
    ObjectID: str = Field(default_factory=lambda: str(uuid.uuid4()))
    SourcePaperID: str
    TargetPaperID: str
    ContextEvidenceID: str | None = None
