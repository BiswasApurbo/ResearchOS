import json
import time
import tracemalloc
from pathlib import Path

from researchos.graph_engine.pipeline.context import GraphContext
from researchos.graph_engine.pipeline.orchestrator import GraphOrchestrator
from researchos.graph_engine.pipeline.stages import (
    EdgeBuilderStage,
    GraphStatisticsStage,
    LoadEntitiesStage,
    LoadEvidenceStage,
    NodeBuilderStage,
    StorageStage,
    ValidationStage,
)
from researchos.graph_engine.queries.search import GraphSearch
from researchos.graph_engine.queries.traversal import GraphTraversal


def run_benchmark():
    print("Starting Knowledge Graph construction benchmark...")
    
    # 1. Setup Data Paths
    storage_base = Path("../evidence_engine/tests/test_storage")
    evidence_paths = list(storage_base.rglob("Evidence.parquet"))
    
    entity_path = Path("../evidence_engine/tests/test_storage/entities_canonical_db_v1/CanonicalEntity.parquet")
    
    # We will simulate missing files with empty structures if they don't exist yet,
    # but the prompt implies they should be read from the pipeline if running locally.
    
    context = GraphContext(
        EntityParquetPath=entity_path,
        EvidenceParquetPaths=evidence_paths
    )
    
    stages = [
        LoadEntitiesStage(),
        LoadEvidenceStage(),
        NodeBuilderStage(),
        EdgeBuilderStage(),
        ValidationStage(),
        GraphStatisticsStage(),
        StorageStage(base_dir=str(Path("test_storage").absolute()))
    ]
    
    orchestrator = GraphOrchestrator(stages)
    
    tracemalloc.start()
    start_time = time.time()
    
    context = orchestrator.execute(context)
    
    end_time = time.time()
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    build_time = end_time - start_time
    
    print(f"Graph Construction Time: {build_time:.4f} seconds")
    print(f"Peak Memory Usage: {peak_mem / 1024 / 1024:.2f} MB")
    
    # Query Engine Latency Tests
    search = GraphSearch(context.Graph)
    traversal = GraphTraversal(context.Graph)
    
    q_start = time.time()
    _ = search.find_entity("resnet50")
    _ = search.find_entity("transformer")
    q_end = time.time()
    search_latency = (q_end - q_start) / 2
    
    q_start = time.time()
    if context.Graph.get_all_nodes():
        node_id = context.Graph.get_all_nodes()[0].NodeID
        _ = traversal.all_supporting_evidence(node_id)
    q_end = time.time()
    traversal_latency = q_end - q_start
    
    print(f"Search Query Latency (avg): {search_latency*1000:.2f} ms")
    print(f"Traversal Latency (single): {traversal_latency*1000:.2f} ms")
    
    metrics = context.Metrics
    metrics["Benchmark"] = {
        "ConstructionTimeSec": build_time,
        "PeakMemoryMB": peak_mem / 1024 / 1024,
        "SearchLatencyMs": search_latency * 1000,
        "TraversalLatencyMs": traversal_latency * 1000
    }
    
    print("\n=== Graph Metrics ===")
    print(json.dumps({k: v for k, v in metrics.items() if k != "Benchmark"}, indent=4))
    
    print("\n=== Errors / Warnings ===")
    if context.Errors:
        for err in context.Errors[:10]:
            print(f"- {err}")
        if len(context.Errors) > 10:
            print(f"... and {len(context.Errors) - 10} more.")
    else:
        print("None")
        
    # Write GraphAudit
    with open("test_storage/graph_output/GraphAudit.md", "a") as f:
        f.write("\n## Benchmark\n")
        f.write("```json\n" + json.dumps(metrics["Benchmark"], indent=4) + "\n```\n")

if __name__ == "__main__":
    run_benchmark()
