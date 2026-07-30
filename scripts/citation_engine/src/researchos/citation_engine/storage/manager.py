import json
from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from researchos.citation_engine.citation.models import (
    CitationGraphEdge,
    FormattedCitation,
)


class CitationStorageManager:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
    def save_outputs(self, 
                     citations: list[FormattedCitation],
                     graph: list[CitationGraphEdge],
                     metrics: dict[str, Any]):
        
        if not citations:
            return
            
        cit_dicts = [c.model_dump() for c in citations]
        df = pd.DataFrame(cit_dicts)
        table = pa.Table.from_pandas(df)
        pq.write_table(table, str(self.base_dir / "Citation.parquet"))
        
        if graph:
            g_dicts = [g.model_dump() for g in graph]
            g_df = pd.DataFrame(g_dicts)
            g_table = pa.Table.from_pandas(g_df)
            pq.write_table(g_table, str(self.base_dir / "CitationGraph.parquet"))
            
        # Text based formats
        with open(self.base_dir / "BibTeX.bib", "w") as f:
            f.write("\n\n".join([c.BibTeX for c in citations]))
            
        with open(self.base_dir / "IEEEReferences.txt", "w") as f:
            f.write("\n".join([f"[{i+1}] {c.IEEE}" for i, c in enumerate(citations)]))
            
        with open(self.base_dir / "APAReferences.txt", "w") as f:
            f.write("\n\n".join([c.APA for c in citations]))
            
        with open(self.base_dir / "References.ris", "w") as f:
            for c in citations:
                paper = {"title": c.CitationKey, "doi": c.DOI} # simplified RIS
                f.write(f"TY  - JOUR\nTI  - {paper['title']}\nDO  - {paper['doi']}\nER  - \n\n")
                
        with open(self.base_dir / "References.csl.json", "w") as f:
            csl_data = [{"id": c.CitationKey, "type": "article-journal", "title": c.CitationKey, "DOI": c.DOI} for c in citations]
            json.dump(csl_data, f, indent=4)
            
        # Metrics & Manifest
        with open(self.base_dir / "CitationMetrics.json", "w") as f:
            json.dump(metrics, f, indent=4)
            
        manifest_data = [{"Metric": k, "Value": v} for k, v in metrics.items()]
        m_df = pd.DataFrame(manifest_data)
        m_df.to_csv(self.base_dir / "CitationManifest.csv", index=False)
