
from pydantic import BaseModel


class CacheIdentity(BaseModel):
    PDF_ID: str
    Checksum: str
    ParserVersion: int
    PipelineVersion: str
    ConfigurationHash: str
    StageVersions: dict[str, int]
