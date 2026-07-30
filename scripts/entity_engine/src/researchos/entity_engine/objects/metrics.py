from pydantic import BaseModel


class EntityManifestRecord(BaseModel):
    EngineVersion: int
    TotalCanonicalEntities: int
    TotalAliases: int
    TotalReviewQueue: int
    Timestamp: str
    Status: str

class EntityArtifactRecord(BaseModel):
    ArtifactID: str
    ArtifactType: str
    EngineVersion: int
    CreatedTime: str
    Checksum: str
    StorageLocation: str
    Compression: str = "snappy"
    Status: str
