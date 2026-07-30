import json
import time
from pathlib import Path

import psutil
from researchos.gap_engine.pipeline.context import GapContext
from researchos.gap_engine.pipeline.orchestrator import GapOrchestrator
from researchos.gap_engine.pipeline.stages import (
    FutureWorkExtractionStage,
    LoadContextStage,
    StorageStage,
    TemporalTrendStage,
    TopologyGapStage,
)
from researchos.gap_engine.validation.validator import GapValidator


def run_benchmark():
    print("Starting Gap Engine benchmark...")
    
    storage_base = Path("../evidence_engine/tests/test_storage")
    evidence_paths = list(storage_base.rglob("Evidence.parquet"))
    
    entity_path = Path("../evidence_engine/tests/test_storage/entities_canonical_db_v1/CanonicalEntity.parquet")
    graph_edges = Path("../graph_engine/test_storage/graph_output/Edges.parquet")
    taxonomy_nodes = Path("../taxonomy_engine/test_storage/taxonomy_output/TaxonomyNodes.parquet")
    
    context = GapContext(
        EvidenceParquetPaths=evidence_paths,
        EntityParquetPath=entity_path,
        GraphEdgesPath=graph_edges,
        TaxonomyNodesPath=taxonomy_nodes
    )
    
    stages = [
        LoadContextStage(),
        TemporalTrendStage(),
        TopologyGapStage(),
        FutureWorkExtractionStage(),
        StorageStage(base_dir="test_storage")
    ]
    
    orchestrator = GapOrchestrator(stages)
    
    process = psutil.Process()
    mem_before = process.memory_info().rss
    start_time = time.perf_counter()
    
    context = orchestrator.execute(context)
    
    # Validation
    validator = GapValidator(context.Trends, context.Gaps, context.Opportunities, context.FutureWorks)
    success, errors = validator.validate()
    context.Metrics["ValidationPassed"] = success
    context.Errors.extend(errors)
    
    end_time = time.perf_counter()
    mem_after = process.memory_info().rss
    
    print(f"Construction Time: {end_time - start_time:.4f} seconds")
    print(f"Peak Memory Usage: {(mem_after - mem_before) / (1024*1024):.2f} MB")
    
    print("\n=== Gap Metrics ===")
    print(json.dumps(context.Metrics, indent=4))
    
    print("\n=== Errors / Warnings ===")
    if not context.Errors:
        print("None")
    else:
        for err in context.Errors[:10]:
            print(f"- {err}")

if __name__ == "__main__":
    run_benchmark()
