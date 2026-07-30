import json
import logging
import time
from pathlib import Path

from researchos.query_engine.pipeline.context import QueryContext
from researchos.query_engine.pipeline.orchestrator import QueryOrchestrator
from researchos.query_engine.pipeline.stages import (
    AnswerAssemblyStage,
    CitationAssemblyStage,
    EntityResolutionStage,
    EvidenceRetrievalStage,
    GraphTraversalStage,
    QueryParserStage,
    ValidationStage,
)
from researchos.query_engine.storage.manager import QueryStorageManager

logging.basicConfig(level=logging.INFO)

def run_benchmark():
    base_dir = Path("../evidence_engine/tests/test_storage").resolve()
    
    stages = [
        QueryParserStage(),
        EntityResolutionStage(),
        GraphTraversalStage(),
        EvidenceRetrievalStage(),
        CitationAssemblyStage(),
        AnswerAssemblyStage(),
        ValidationStage()
    ]
    
    orchestrator = QueryOrchestrator(stages)
    context = QueryContext(
        QueryString="Which datasets are most commonly used for diabetic retinopathy?",
        EntityPath=base_dir / "CanonicalEntity.parquet",
        EvidencePath=base_dir / "Evidence.parquet"
    )
    
    start = time.time()
    context = orchestrator.execute(context)
    runtime = time.time() - start
    
    sm = QueryStorageManager(base_dir=base_dir / "query_output")
    sm.save_outputs(context)
    
    metrics = context.Metrics.copy()
    metrics["ProcessingTime"] = runtime
    metrics["EvidenceCount"] = len(context.RetrievedEvidence)
    
    print("\n=== Benchmark Results ===")
    print(json.dumps(metrics, indent=4))
        
if __name__ == "__main__":
    run_benchmark()
