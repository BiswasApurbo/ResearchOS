import hashlib
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Union

import pyarrow as pa
import pyarrow.parquet as pq
from researchos.entity_engine.objects.alias import AliasLedgerRecord
from researchos.entity_engine.objects.canonical_entity import CanonicalEntity
from researchos.entity_engine.objects.metrics import (
    EntityArtifactRecord,
    EntityManifestRecord,
)
from researchos.entity_engine.objects.review_queue import EntityReviewRecord

EntityObject = Union[CanonicalEntity, AliasLedgerRecord, EntityReviewRecord]

class EntityStorageManager:
    """Storage Manager exclusively for Entity Engine output."""
    
    def __init__(self, base_dir: Path, engine_version: int):
        self.base_dir = base_dir
        self.engine_version = engine_version
        
    def write_parquet(self, objects: list[EntityObject], target_path: Path):
        if not objects:
            return
            
        # Convert objects to dictionaries
        dicts = [obj.model_dump() for obj in objects]
        
        # We enforce string types for complex fields to avoid nested struct issues in parquet
        for d in dicts:
            for k, v in d.items():
                if isinstance(v, (list, dict)):
                    d[k] = json.dumps(v)
                    
        table = pa.Table.from_pylist(dicts)
        pq.write_table(table, str(target_path), compression="snappy")
        
    def save_entity_objects(self, dataset_id: str, objects: list[EntityObject], metrics: dict):
        output_dir = self.base_dir / f"entities_{dataset_id}_v{self.engine_version}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        grouped = defaultdict(list)
        for obj in objects:
            grouped[obj.ObjectType].append(obj)
            
        artifacts = []
        
        for obj_type, objs in grouped.items():
            target_path = output_dir / f"{obj_type}.parquet"
            self.write_parquet(objs, target_path)
            
            checksum = hashlib.sha256()
            with open(target_path, "rb") as f:
                checksum.update(f.read())
            file_hash = checksum.hexdigest()
            
            artifacts.append(EntityArtifactRecord(
                ArtifactID=f"{dataset_id}_v{self.engine_version}_{obj_type}",
                ArtifactType=obj_type,
                EngineVersion=self.engine_version,
                CreatedTime=datetime.utcnow().isoformat() + "Z",
                Checksum=file_hash,
                StorageLocation=str(target_path),
                Compression="snappy",
                Status="VERIFIED"
            ))
            
        # Write manifest
        manifest = EntityManifestRecord(
            EngineVersion=self.engine_version,
            TotalCanonicalEntities=len(grouped.get("CanonicalEntity", [])),
            TotalAliases=len(grouped.get("AliasLedger", [])),
            TotalReviewQueue=len(grouped.get("EntityReviewQueue", [])),
            Timestamp=datetime.utcnow().isoformat() + "Z",
            Status="SUCCESS"
        )
        
        manifest_path = output_dir / "entity_manifest.json"
        with open(manifest_path, "w") as f:
            json.dump(manifest.model_dump(), f, indent=4)
            
        artifacts_path = output_dir / "entity_artifacts.json"
        with open(artifacts_path, "w") as f:
            json.dump([a.model_dump() for a in artifacts], f, indent=4)
