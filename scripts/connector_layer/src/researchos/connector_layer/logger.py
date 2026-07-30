import json
import logging
import os
import sys
from typing import Any


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.hasHandlers():
        logger.propagate = False
        logger.setLevel(logging.DEBUG)
        c_handler = logging.StreamHandler(sys.stdout)
        c_handler.setLevel(logging.INFO)
        c_format = logging.Formatter('%(levelname)s - %(name)s - %(message)s')
        c_handler.setFormatter(c_format)
        logger.addHandler(c_handler)
    return logger

class ReportGenerator:
    """Generates structured execution logs for ResearchOS."""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        
    def write_health_report(self, health_data: dict[str, Any]):
        path = os.path.join(self.log_dir, "HealthReport.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(health_data, f, indent=2)
            
    def write_execution_metrics(self, metrics: dict[str, Any]):
        path = os.path.join(self.log_dir, "ExecutionMetrics.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2)
            
    def write_execution_report_md(self, metrics: dict[str, Any], health_data: dict[str, Any]):
        path = os.path.join(self.log_dir, "ExecutionReport.md")
        md = f"""# Execution Report
**Time**: {metrics.get('execution_time_seconds', 0):.2f}s
**Query**: `{metrics.get('query', '')}`

## Metrics
- Total Raw Hits: {metrics.get('raw_hits', 0)}
- Validation Failures: {metrics.get('validation_failures', 0)}
- Unique Papers Saved: {metrics.get('accepted_hits', 0)}

## Health Status
"""
        for source, data in health_data.items():
            md += f"- **{source}**: {data['status']} ({data.get('hits', 0)} hits)\n"
            
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
