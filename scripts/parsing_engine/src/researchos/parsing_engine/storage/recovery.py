import hashlib
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field

from .manifest_store import IManifestStore


class RecoveryReport(BaseModel):
    ReportID: str
    PDF_ID: str
    Timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    DetectedIssues: list[str]
    ActionsTaken: list[str]
    RecoverySuccessful: bool
    FatalError: str | None = None

class RecoverySystem:
    def __init__(self, manifest_store: IManifestStore, base_dir: Path):
        self.manifest_store = manifest_store
        self.base_dir = base_dir

    def audit_and_recover(self, pdf_id: str, version: int) -> RecoveryReport:
        import uuid
        report = RecoveryReport(
            ReportID=str(uuid.uuid4()),
            PDF_ID=pdf_id,
            DetectedIssues=[],
            ActionsTaken=[],
            RecoverySuccessful=False
        )
        output_dir = self.base_dir / f"{pdf_id}_v{version}"
        
        if not output_dir.exists():
            report.DetectedIssues.append("Missing output directory")
            report.FatalError = "Nothing to recover"
            return report
            
        manifest_path = output_dir / "manifest.csv"
        if not manifest_path.exists():
            report.DetectedIssues.append("Missing local manifest")
            # If manifest is missing, we must purge to avoid orphaned parquets
            self._purge_directory(output_dir)
            report.ActionsTaken.append("Purged output directory due to missing manifest")
            report.RecoverySuccessful = True
            return report
            
        try:
            artifacts = self.manifest_store.read_local_manifest(manifest_path)
            if not artifacts:
                raise ValueError("Corrupted or empty manifest")
        except Exception as e:
            report.DetectedIssues.append(f"Corrupted local manifest: {e!s}")
            self._purge_directory(output_dir)
            report.ActionsTaken.append("Purged output directory due to corrupted manifest")
            report.RecoverySuccessful = True
            return report
            
        # Verify artifacts
        artifacts_valid = True
        for art in artifacts:
            target_path = Path(art.StorageLocation)
            if not target_path.exists():
                report.DetectedIssues.append(f"Missing artifact {art.ArtifactType}")
                artifacts_valid = False
                continue
            
            # Checksum
            try:
                chm = hashlib.sha256()
                with open(target_path, "rb") as f:
                    chm.update(f.read())
                actual_hash = chm.hexdigest()
                
                if actual_hash != art.Checksum:
                    report.DetectedIssues.append(f"Checksum mismatch for {art.ArtifactType}")
                    artifacts_valid = False
            except PermissionError:
                report.DetectedIssues.append(f"Permission denied accessing {art.ArtifactType}")
                artifacts_valid = False
            except Exception as e:
                report.DetectedIssues.append(f"Error accessing {art.ArtifactType}: {e!s}")
                artifacts_valid = False
                
        if not artifacts_valid:
            self._purge_directory(output_dir)
            report.ActionsTaken.append("Purged output directory due to invalid artifacts")
        else:
            report.ActionsTaken.append("All artifacts verified successfully")
            
        report.RecoverySuccessful = True
        return report

    def _purge_directory(self, dir_path: Path):
        import shutil
        if dir_path.exists():
            shutil.rmtree(dir_path, ignore_errors=True)
