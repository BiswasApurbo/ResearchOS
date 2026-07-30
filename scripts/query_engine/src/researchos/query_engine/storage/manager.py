import json
from pathlib import Path

import pandas as pd
from researchos.query_engine.pipeline.context import QueryContext


class QueryStorageManager:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
    def save_outputs(self, context: QueryContext):
        if not context.Answer:
            return
            
        # Write Answer.md
        with open(self.base_dir / "Answer.md", "w") as f:
            f.write(f"# Query: {context.Answer.Query}\n\n")
            f.write(context.Answer.MarkdownAnswer)
            
        # Write Metrics
        with open(self.base_dir / "AnswerMetrics.json", "w") as f:
            metrics = context.Metrics.copy()
            metrics["Intent"] = context.Answer.Intent.value
            json.dump(metrics, f, indent=4)
            
        # Write Traceability
        trace_data = {
            "Query": context.QueryString,
            "ResolvedEntities": context.ResolvedEntityIDs,
            "EvidenceIDs": context.Answer.EvidenceIDs,
            "PaperIDs": context.Answer.PaperIDs
        }
        with open(self.base_dir / "TraceabilityReport.json", "w") as f:
            json.dump(trace_data, f, indent=4)
            
        # Write CSVs
        if context.RetrievedEvidence:
            ev_data = [e.model_dump() for e in context.RetrievedEvidence]
            pd.DataFrame(ev_data).to_csv(self.base_dir / "RetrievedEvidence.csv", index=False)
            
        if context.Answer.PaperIDs:
            pd.DataFrame([{"PaperID": pid} for pid in context.Answer.PaperIDs]).to_csv(self.base_dir / "RetrievedPapers.csv", index=False)
