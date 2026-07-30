from pathlib import Path

from .cache_key import CacheIdentity
from .manifest_store import IManifestStore


class CacheManager:
    def __init__(self, base_dir: Path, manifest_store: IManifestStore):
        self.base_dir = base_dir
        self.manifest_store = manifest_store
        
    def is_cached(self, identity: CacheIdentity) -> bool:
        output_dir = self.base_dir / f"{identity.PDF_ID}_v{identity.ParserVersion}"
        # Cache must match exactly the pipeline/config checksums
        # For MVP, we check if the manifest exists and hasn't been corrupted.
        manifest_path = output_dir / "manifest.csv"
        if not manifest_path.exists():
            return False
            
        artifacts = self.manifest_store.read_local_manifest(manifest_path)
        if not artifacts:
            return False
            
        # If any artifact is missing, cache is invalid
        for art in artifacts:
            if not Path(art.StorageLocation).exists():
                return False
        return True
