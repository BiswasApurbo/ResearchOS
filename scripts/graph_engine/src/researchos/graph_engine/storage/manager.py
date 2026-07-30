import csv
import json
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from researchos.graph_engine.graph.graph import KnowledgeGraph


class GraphStorageManager:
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
        
    def save_graph(self, graph: KnowledgeGraph, metrics: dict, output_dir_name: str = "graph_output"):
        output_dir = self.base_dir / output_dir_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        nodes = graph.get_all_nodes()
        edges = graph.get_all_edges()
        
        # Write Parquet files
        nodes_path = output_dir / "Nodes.parquet"
        edges_path = output_dir / "Edges.parquet"
        
        self._write_parquet([n.model_dump() for n in nodes], nodes_path)
        self._write_parquet([e.model_dump() for e in edges], edges_path)
        
        # Write GraphMetrics.json
        metrics_path = output_dir / "GraphMetrics.json"
        with open(metrics_path, "w") as f:
            json.dump(metrics, f, indent=4)
            
        # Write GraphManifest.csv
        manifest_path = output_dir / "GraphManifest.csv"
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
            
        # Write GraphAudit.md
        audit_path = output_dir / "GraphAudit.md"
        with open(audit_path, "w") as f:
            f.write("# Knowledge Graph Audit\n\n")
            f.write("```json\n" + json.dumps(metrics, indent=4) + "\n```\n")
