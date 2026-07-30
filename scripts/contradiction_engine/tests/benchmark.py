import json
import time
from pathlib import Path

import psutil
from researchos.contradiction_engine.pipeline.context import ContradictionContext
from researchos.contradiction_engine.pipeline.orchestrator import (
    ContradictionOrchestrator,
)
from researchos.contradiction_engine.pipeline.stages import (
    ClusterFormationStage,
    LoadContextStage,
    PolarityDetectionStage,
    StorageStage,
)
from researchos.contradiction_engine.validation.validator import ContradictionValidator


def run_benchmark():
    print("Starting Contradiction Engine benchmark...")
    
    storage_base = Path("../evidence_engine/tests/test_storage")
    evidence_paths = list(storage_base.rglob("Evidence.parquet"))
    
    entity_path = Path("../evidence_engine/tests/test_storage/entities_canonical_db_v1/CanonicalEntity.parquet")
    graph_edges = Path("../graph_engine/test_storage/graph_output/Edges.parquet")
    
    context = ContradictionContext(
        EvidenceParquetPaths=evidence_paths,
        EntityParquetPath=entity_path,
        GraphEdgesPath=graph_edges
    )
    
    stages = [
        LoadContextStage(),
        PolarityDetectionStage(),
        ClusterFormationStage(),
        StorageStage(base_dir="test_storage")
    ]
    
    orchestrator = ContradictionOrchestrator(stages)
    
    process = psutil.Process()
    mem_before = process.memory_info().rss
    start_time = time.perf_counter()
    
    context = orchestrator.execute(context)
    
    # Validation
    validator = ContradictionValidator(context.Contradictions, context.Agreements)
    success, errors = validator.validate()
    context.Metrics["ValidationPassed"] = success
    context.Errors.extend(errors)
    
    end_time = time.perf_counter()
    mem_after = process.memory_info().rss
    
    print(f"Construction Time: {end_time - start_time:.4f} seconds")
    print(f"Peak Memory Usage: {(mem_after - mem_before) / (1024*1024):.2f} MB")
    
    print("\n=== Conflict Metrics ===")
    print(json.dumps(context.Metrics, indent=4))
    
    print("\n=== Errors / Warnings ===")
    if not context.Errors:
        print("None")
    else:
        for err in context.Errors[:10]:
            print(f"- {err}")

if __name__ == "__main__":
    run_benchmark()
