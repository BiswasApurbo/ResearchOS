
from pydantic import BaseModel


class ArtifactRecord(BaseModel):
    ArtifactID: str
    ArtifactType: str
    ParserVersion: int
    CreatedTime: str
    Checksum: str
    StorageLocation: str
    Compression: str
    ProducerStage: str
    Dependencies: list[str]
    Status: str
    
    # Optional fields for non-CSV storage expansion
    StorageAdapter: str | None = "local_fs"
