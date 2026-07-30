import hashlib
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from researchos.parsing_engine.models import ParseManifestRecord
from researchos.parsing_engine.objects import BaseParsedObject

from .artifact_registry import ArtifactRecord
from .cache_manager import CacheManager
from .manifest_store import CSVManifestStore, IManifestStore
from .parquet_writer import ParquetWriter
from .recovery import RecoveryReport, RecoverySystem
from .version_manager import VersionManager


class StorageManager:
    """The singular public entry point for storage operations."""
    
    def __init__(self, base_dir: Path, parser_version: int, manifest_store: IManifestStore = None):
        self.base_dir = base_dir
        self.version_manager = VersionManager(parser_version)
        self.manifest_store = manifest_store or CSVManifestStore()
        self.cache_manager = CacheManager(base_dir, self.manifest_store)
        self.parquet_writer = ParquetWriter()
        self.recovery_system = RecoverySystem(self.manifest_store, base_dir)
        
    def save_parsed_objects(self, pdf_id: str, objects: list[BaseParsedObject], parse_manifest: ParseManifestRecord):
        version = self.version_manager.get_version_prefix()
        output_dir = self.base_dir / f"{pdf_id}_{version}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        grouped = defaultdict(list)
        for obj in objects:
            grouped[obj.ObjectType.value].append(obj)
            
        artifacts = []
        
        for obj_type, objs in grouped.items():
            target_path = output_dir / f"{obj_type}.parquet"
            self.parquet_writer.write_objects(objs, target_path)
            
            checksum = hashlib.sha256()
            with open(target_path, "rb") as f:
                checksum.update(f.read())
            file_hash = checksum.hexdigest()
            
            artifacts.append(ArtifactRecord(
                ArtifactID=f"{pdf_id}_{version}_{obj_type}",
                ArtifactType=obj_type,
                ParserVersion=self.version_manager.parser_version,
                CreatedTime=datetime.utcnow().isoformat() + "Z",
                Checksum=file_hash,
                StorageLocation=str(target_path),
                Compression="snappy",
                ProducerStage="ObjectConstruction",
                Dependencies=[],
                Status="VERIFIED"
            ))
            
        manifest_path = output_dir / "manifest.csv"
        self.manifest_store.write_local_manifest(artifacts, manifest_path)
        
        global_manifest = self.base_dir / "GlobalParseManifest.csv"
        self.manifest_store.append_global_manifest(parse_manifest, global_manifest)

    def recover(self, pdf_id: str, version: int) -> RecoveryReport:
        return self.recovery_system.audit_and_recover(pdf_id, version)
