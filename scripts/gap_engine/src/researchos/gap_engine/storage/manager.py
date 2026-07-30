import csv
import json
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


class GapStorageManager:
    def __init__(self, base_dir: Path | str):
        self.base_dir = Path(base_dir)
        
    def _write_parquet(self, dicts: list, path: Path):
        if not dicts:
            return
            
        for d in dicts:
            for k, v in d.items():
                if isinstance(v, (list, dict)):
                    d[k] = json.dumps(v)
                elif hasattr(v, "value"): # Enum
                    d[k] = v.value
                    
        table = pa.Table.from_pylist(dicts)
        pq.write_table(table, str(path), compression="snappy")
        
    def save(self, trends: list, gaps: list, opportunities: list, future_works: list, metrics: dict, output_dir_name: str = "gap_output"):
        output_dir = self.base_dir / output_dir_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        self._write_parquet([x.model_dump() for x in trends], output_dir / "Trend.parquet")
        self._write_parquet([x.model_dump() for x in gaps], output_dir / "Gap.parquet")
        self._write_parquet([x.model_dump() for x in opportunities], output_dir / "Opportunity.parquet")
        self._write_parquet([x.model_dump() for x in future_works], output_dir / "FutureWork.parquet")
        
        metrics_path = output_dir / "GapMetrics.json"
        with open(metrics_path, "w") as f:
            json.dump(metrics, f, indent=4)
            
        manifest_path = output_dir / "GapManifest.csv"
        manifest_data = {
            "Timestamp": datetime.utcnow().isoformat() + "Z",
            "TrendCount": len(trends),
            "GapCount": len(gaps),
            "OpportunityCount": len(opportunities),
            "FutureWorkCount": len(future_works),
            "Status": "SUCCESS"
        }
        write_header = not manifest_path.exists()
        with open(manifest_path, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(manifest_data.keys()))
            if write_header:
                writer.writeheader()
            writer.writerow(manifest_data)
