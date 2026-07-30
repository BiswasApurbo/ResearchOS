import hashlib
import os
import shutil
from pathlib import Path

import pandas as pd

from .models import PDFManifestRecord


class GlobalStorageManager:
    def __init__(self, root_dir: str = "~/.researchos/binary_repo"):
        self.root_dir = Path(os.path.expanduser(root_dir))
        self.verified_dir = self.root_dir / "verified"
        self.incoming_dir = self.root_dir / "incoming"
        self.corrupted_dir = self.root_dir / "corrupted"
        self.manifest_path = self.root_dir / "GlobalPDFManifest.csv"
        
        self._initialize_fs()

    def _initialize_fs(self):
        """Ensures the global folder structure exists."""
        self.verified_dir.mkdir(parents=True, exist_ok=True)
        self.incoming_dir.mkdir(parents=True, exist_ok=True)
        self.corrupted_dir.mkdir(parents=True, exist_ok=True)
        
        if not self.manifest_path.exists():
            df = pd.DataFrame(columns=list(PDFManifestRecord.model_fields.keys()))
            df.to_csv(self.manifest_path, index=False)

    def compute_sha256(self, file_path: Path) -> str:
        """Computes SHA256 of a binary file."""
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def check_exists(self, pdf_id: str) -> bool:
        """Checks if a PDF_ID (SHA256) is already verified globally."""
        target_path = self.verified_dir / f"{pdf_id}.pdf"
        return target_path.exists()

    def store_verified_pdf(self, source_path: Path, manifest_record: PDFManifestRecord):
        """Moves a downloaded file into global storage and appends the manifest."""
        target_path = self.verified_dir / f"{manifest_record.PDF_ID}.pdf"
        
        if not target_path.exists():
            shutil.move(str(source_path), str(target_path))
        else:
            # If it already exists physically, just clean up the source
            if source_path.exists():
                source_path.unlink()
                
        # Append to manifest
        df = pd.DataFrame([manifest_record.model_dump()])
        df.to_csv(self.manifest_path, mode='a', header=False, index=False)
        
    def reject_corrupted(self, source_path: Path, reason: str):
        """Moves a failed file to the corrupted directory for inspection."""
        target_path = self.corrupted_dir / f"corrupt_{source_path.name}"
        shutil.move(str(source_path), str(target_path))
