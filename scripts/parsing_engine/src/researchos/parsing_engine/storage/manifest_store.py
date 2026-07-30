import json
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd
from researchos.parsing_engine.models import ParseManifestRecord

from .artifact_registry import ArtifactRecord


class IManifestStore(ABC):
    @abstractmethod
    def write_local_manifest(self, artifacts: list[ArtifactRecord], target_path: Path):
        pass
        
    @abstractmethod
    def read_local_manifest(self, source_path: Path) -> list[ArtifactRecord]:
        pass
        
    @abstractmethod
    def append_global_manifest(self, record: ParseManifestRecord, global_path: Path):
        pass

class CSVManifestStore(IManifestStore):
    def write_local_manifest(self, artifacts: list[ArtifactRecord], target_path: Path):
        import os
        import shutil
        import tempfile
        df = pd.DataFrame([art.model_dump() for art in artifacts])
        fd, temp_path = tempfile.mkstemp(suffix=".csv")
        os.close(fd)
        try:
            df.to_csv(temp_path, index=False)
            shutil.move(temp_path, target_path)
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e

    def read_local_manifest(self, source_path: Path) -> list[ArtifactRecord]:
        if not source_path.exists():
            return []
        try:
            df = pd.read_csv(source_path)
            df = df.where(pd.notnull(df), None)
            
            records = []
            for row in df.to_dict(orient="records"):
                if isinstance(row.get("Dependencies"), str):
                    row["Dependencies"] = json.loads(row["Dependencies"].replace("'", '"'))
                records.append(ArtifactRecord(**row))
            return records
        except Exception as e:
            print("ERROR READING MANIFEST:", e)
            return []

    def append_global_manifest(self, record: ParseManifestRecord, global_path: Path):
        # Basic atomic append simulation (needs filelock in prod)
        with open(global_path, "a") as f:
            f.write(f"{record.PDF_ID},{record.ParserVersion},{record.Status.value}\n")
