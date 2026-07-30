from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from researchos.synthesis_engine.synthesis.models import (
    ComparisonTableRecord,
    ConsensusRecord,
    EvidenceChainRecord,
    ResearchNarrativeBlock,
    SynthesisSection,
)


class SynthesisStorageManager:
    def __init__(self, base_dir: Path, engine_version: int = 1):
        self.base_dir = base_dir
        self.engine_version = engine_version
        
    def _save_parquet(self, data: list[Any], schema_class, path: Path):
        if not data:
            return
            
        dicts = [d.model_dump() for d in data]
        df = pd.DataFrame(dicts)
        table = pa.Table.from_pandas(df)
        pq.write_table(table, str(path))
        
    def save_outputs(self, 
                     synthesis: list[SynthesisSection],
                     consensus: list[ConsensusRecord],
                     comparison: list[ComparisonTableRecord],
                     narrative: list[ResearchNarrativeBlock],
                     chains: list[EvidenceChainRecord],
                     metrics: dict[str, Any]):
                         
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        self._save_parquet(synthesis, SynthesisSection, self.base_dir / "SynthesisSection.parquet")
        self._save_parquet(consensus, ConsensusRecord, self.base_dir / "Consensus.parquet")
        self._save_parquet(comparison, ComparisonTableRecord, self.base_dir / "ComparisonTable.parquet")
        self._save_parquet(narrative, ResearchNarrativeBlock, self.base_dir / "ResearchNarrative.parquet")
        self._save_parquet(chains, EvidenceChainRecord, self.base_dir / "EvidenceChain.parquet")
        
        # Save metrics
        import json
        with open(self.base_dir / "SynthesisMetrics.json", "w") as f:
            json.dump(metrics, f, indent=4)
            
        # Save manifest
        manifest_data = [{"Metric": k, "Value": v} for k, v in metrics.items()]
        df = pd.DataFrame(manifest_data)
        df.to_csv(self.base_dir / "WritingManifest.csv", index=False)
