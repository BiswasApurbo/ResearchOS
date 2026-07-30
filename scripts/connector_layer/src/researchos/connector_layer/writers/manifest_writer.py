import os
from datetime import datetime
from typing import Any

import yaml


class ManifestWriter:
    def __init__(self, log_dir: str = "logs/sessions"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        
    def write_manifest(self, session_id: str, context: Any, metrics: dict[str, Any]):
        filepath = os.path.join(self.log_dir, f"{session_id}.yaml")
        
        manifest_data = {
            "session_id": session_id,
            "timestamp": f"{datetime.utcnow().isoformat()}Z",
            "query": context.query,
            "execution_time_seconds": round(metrics.get("execution_time", 0), 2),
            "health_score": metrics.get("health_report", {}),
            "records_retrieved": metrics.get("raw_hits", 0),
            "records_accepted": metrics.get("accepted_hits", 0),
            "validation_failures": metrics.get("validation_failures", 0),
            "output_path": metrics.get("output_path", "")
        }
        
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                yaml.dump(manifest_data, f, sort_keys=False, default_flow_style=False)
        except Exception as e:
            print(f"Failed to write manifest: {e}")
