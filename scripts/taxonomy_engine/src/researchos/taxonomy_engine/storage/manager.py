import csv
import json
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from researchos.taxonomy_engine.taxonomy.hierarchy import TaxonomyHierarchy


class TaxonomyStorageManager:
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
                    
        table = pa.Table.from_pylist(dicts)
        pq.write_table(table, str(path), compression="snappy")
        
    def save_taxonomy(self, hierarchy: TaxonomyHierarchy, metrics: dict, output_dir_name: str = "taxonomy_output"):
        output_dir = self.base_dir / output_dir_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        nodes = hierarchy.get_all_nodes()
        edges = hierarchy.get_all_edges()
        
        # Write Parquet
        nodes_path = output_dir / "TaxonomyNodes.parquet"
        edges_path = output_dir / "TaxonomyEdges.parquet"
        
        self._write_parquet([n.model_dump() for n in nodes], nodes_path)
        self._write_parquet([e.model_dump() for e in edges], edges_path)
        
        # Write Metrics
        metrics_path = output_dir / "TaxonomyMetrics.json"
        with open(metrics_path, "w") as f:
            json.dump(metrics, f, indent=4)
            
        # Write Manifest
        manifest_path = output_dir / "TaxonomyManifest.csv"
        manifest_data = {
            "Timestamp": datetime.utcnow().isoformat() + "Z",
            "NodeCount": len(nodes),
            "EdgeCount": len(edges),
            "Status": "SUCCESS"
        }
        write_header = not manifest_path.exists()
        with open(manifest_path, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(manifest_data.keys()))
            if write_header:
                writer.writeheader()
            writer.writerow(manifest_data)
            
        # Write Audit
        audit_path = output_dir / "TaxonomyAudit.md"
        with open(audit_path, "w") as f:
            f.write("# Taxonomy Engine Audit\n\n")
            f.write("```json\n" + json.dumps(metrics, indent=4) + "\n```\n")
