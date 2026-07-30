from enum import Enum

from pydantic import BaseModel


class QueryIntent(str, Enum):
    ENTITY = "entity"
    PAPER = "paper"
    METHOD = "method"
    DATASET = "dataset"
    METRIC = "metric"
    GAP = "gap"
    CONTRADICTION = "contradiction"
    TAXONOMY = "taxonomy"
    CITATION = "citation"
    UNKNOWN = "unknown"

class EvidenceRetrieval(BaseModel):
    EvidenceID: str
    PaperID: str
    Text: str
    Confidence: float
    Provenance: str

class AnswerOutput(BaseModel):
    Query: str
    Intent: QueryIntent
    MarkdownAnswer: str
    Citations: list[str]
    EvidenceIDs: list[str]
    PaperIDs: list[str]
