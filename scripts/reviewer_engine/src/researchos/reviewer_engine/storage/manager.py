import json
from pathlib import Path

import pandas as pd
from researchos.reviewer_engine.pipeline.context import ReviewerContext


class ReviewerStorageManager:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
    def save_outputs(self, context: ReviewerContext):
        # 1. ReviewMetrics.json
        if context.Score:
            with open(self.base_dir / "ReviewMetrics.json", "w") as f:
                json.dump(context.Score.model_dump(), f, indent=4)
                
        # 2. CoverageReport.json
        cov_data = [c.model_dump() for c in context.CoverageRecords]
        with open(self.base_dir / "CoverageReport.json", "w") as f:
            json.dump(cov_data, f, indent=4)
            
        # 3. UnsupportedClaims.csv
        uc_data = [u.model_dump() for u in context.UnsupportedClaims]
        if uc_data:
            pd.DataFrame(uc_data).to_csv(self.base_dir / "UnsupportedClaims.csv", index=False)
        else:
            pd.DataFrame(columns=["ClaimType","ExtractedString","Section","ParagraphIndex","MissingFrom"]).to_csv(self.base_dir / "UnsupportedClaims.csv", index=False)
            
        # 4. RevisionSuggestions.md
        with open(self.base_dir / "RevisionSuggestions.md", "w") as f:
            f.write("# Revision Suggestions\n\n")
            f.writelines(f"- **{s.Section}** [{s.SuggestionType}]: {s.Description}\n" for s in context.Suggestions)
                
        # 5. ReviewAudit.md
        with open(self.base_dir / "ReviewAudit.md", "w") as f:
            f.write("# Review Audit\n\n")
            if context.Score:
                f.write(f"**Overall Score**: {context.Score.OverallScore}/100\n\n")
            f.write(f"Total Issues: {len(context.Issues)}\n")
            f.write(f"Total Unsupported Claims: {len(context.UnsupportedClaims)}\n")
