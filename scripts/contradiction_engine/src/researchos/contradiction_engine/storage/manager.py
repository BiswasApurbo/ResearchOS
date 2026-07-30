import csv
import json
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


class ContradictionStorageManager:
    def __init__(self, base_dir: Path | str):
        self.base_dir = Path(base_dir)
        
    def _write_parquet(self, dicts: list, path: Path):
        if not dicts:
            return
            
        # Serialize nested fields
        for d in dicts:
            for k, v in d.items():
                if isinstance(v, (list, dict)):
                    d[k] = json.dumps(v)
                elif hasattr(v, "value"): # Enum
                    d[k] = v.value
                    
        table = pa.Table.from_pylist(dicts)
        pq.write_table(table, str(path), compression="snappy")
        
    def save(self, contradictions: list, agreements: list, clusters: list, metrics: dict, output_dir_name: str = "conflict_output"):
        output_dir = self.base_dir / output_dir_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        c_path = output_dir / "Contradiction.parquet"
        a_path = output_dir / "Agreement.parquet"
        cl_path = output_dir / "ConflictCluster.parquet"
        
        self._write_parquet([c.model_dump() for c in contradictions], c_path)
        self._write_parquet([a.model_dump() for a in agreements], a_path)
        self._write_parquet([c.model_dump() for c in clusters], cl_path)
        
        metrics_path = output_dir / "ConflictMetrics.json"
        with open(metrics_path, "w") as f:
            json.dump(metrics, f, indent=4)
            
        manifest_path = output_dir / "ContradictionManifest.csv"
        manifest_data = {
            "Timestamp": datetime.utcnow().isoformat() + "Z",
            "ContradictionCount": len(contradictions),
            "AgreementCount": len(agreements),
            "ClusterCount": len(clusters),
            "Status": "SUCCESS"
        }
        write_header = not manifest_path.exists()
        with open(manifest_path, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(manifest_data.keys()))
            if write_header:
                writer.writeheader()
            writer.writerow(manifest_data)
