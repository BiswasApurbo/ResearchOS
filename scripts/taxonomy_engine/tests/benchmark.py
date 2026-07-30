import json
import time
from pathlib import Path

import psutil
from researchos.taxonomy_engine.pipeline.context import TaxonomyContext
from researchos.taxonomy_engine.pipeline.orchestrator import TaxonomyOrchestrator
from researchos.taxonomy_engine.pipeline.stages import (
    EntityGroupingStage,
    HierarchyConstructionStage,
    LoadGraphStage,
    StatisticsStage,
    StorageStage,
    ValidationStage,
)
from researchos.taxonomy_engine.queries.browse import TaxonomyBrowser


def run_benchmark():
    print("Starting Taxonomy Engine benchmark...")
    
    # 1. Setup Data Paths
    graph_nodes = Path("../graph_engine/test_storage/graph_output/Nodes.parquet")
    graph_edges = Path("../graph_engine/test_storage/graph_output/Edges.parquet")
    entity_path = Path("../evidence_engine/tests/test_storage/entities_canonical_db_v1/CanonicalEntity.parquet")
    
    context = TaxonomyContext(
        GraphNodesPath=graph_nodes,
        GraphEdgesPath=graph_edges,
        EntityParquetPath=entity_path
    )
    
    stages = [
        LoadGraphStage(),
        EntityGroupingStage(),
        HierarchyConstructionStage(),
        ValidationStage(),
        StatisticsStage(),
        StorageStage(base_dir="test_storage")
    ]
    
    orchestrator = TaxonomyOrchestrator(stages)
    
    # Track Memory & Time
    process = psutil.Process()
    mem_before = process.memory_info().rss
    start_time = time.perf_counter()
    
    context = orchestrator.execute(context)
    
    end_time = time.perf_counter()
    mem_after = process.memory_info().rss
    
    # Browse Tree test
    browser = TaxonomyBrowser(context.Hierarchy)
    tree_view = browser.browse_tree()
    
    metrics = context.Metrics
    
    print(f"Taxonomy Construction Time: {end_time - start_time:.4f} seconds")
    print(f"Peak Memory Usage: {(mem_after - mem_before) / (1024*1024):.2f} MB")
    
    print("\n=== Taxonomy Metrics ===")
    print(json.dumps(metrics, indent=4, default=str))
    
    print("\n=== Errors / Warnings ===")
    if not context.Errors:
        print("None")
    else:
        for err in context.Errors[:10]:
            print(f"- {err}")
        if len(context.Errors) > 10:
            print(f"... and {len(context.Errors) - 10} more.")
            
    print("\n=== Taxonomy Tree Snippet ===")
    print("\n".join(tree_view.split("\n")[:20]))

if __name__ == "__main__":
    run_benchmark()
