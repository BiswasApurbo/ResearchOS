from pathlib import Path
from typing import Any

import pandas as pd
from researchos.writing_engine.writing.models import ReviewDraft


class WritingStorageManager:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
    def save_outputs(self, draft: ReviewDraft, metrics: dict[str, Any]):
        if not draft:
            return
            
        # Write individual sections
        for sec in draft.Sections:
            filename = sec.Title.replace(" ", "") + ".md"
            with open(self.base_dir / filename, "w") as f:
                f.write(f"# {sec.Title}\n\n{sec.Content}\n")
                
        # Write ReviewDraft.md
        with open(self.base_dir / "ReviewDraft.md", "w") as f:
            f.write(draft.assemble())
            
        # Write Manifest
        manifest_data = [{"Metric": k, "Value": v} for k, v in metrics.items()]
        df = pd.DataFrame(manifest_data)
        df.to_csv(self.base_dir / "WritingManifest.csv", index=False)
