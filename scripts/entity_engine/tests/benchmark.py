import json
import logging
import time
from pathlib import Path

from researchos.entity_engine.pipeline.context import ResolutionContext
from researchos.entity_engine.pipeline.orchestrator import PipelineOrchestrator
from researchos.entity_engine.pipeline.stages import (
    AliasResolutionStage,
    CanonicalEntityStage,
    LoadEvidenceStage,
    NormalizationStage,
    ValidatorStage,
)
from researchos.entity_engine.storage.manager import EntityStorageManager

logging.basicConfig(level=logging.INFO)

def run_benchmark():
    base_dir = Path("../evidence_engine/tests/test_storage").resolve()
    
    # Locate all PDFs that have Evidence.parquet
    pdf_ids = []
    if base_dir.exists():
        for d in base_dir.iterdir():
            if d.is_dir() and (d / "Evidence.parquet").exists():
                pdf_ids.append(d.name)
                
    if not pdf_ids:
        print("No Evidence.parquet found. Using mock for CI/CD.")
        return
        
    print(f"Running Entity Extraction on {len(pdf_ids)} PDFs...")
    
    stages = [
        LoadEvidenceStage(),
        NormalizationStage(),
        AliasResolutionStage(max_distance=2),
        CanonicalEntityStage(),
        ValidatorStage()
    ]
    
    orchestrator = PipelineOrchestrator(stages)
    context = ResolutionContext(PDF_IDs=pdf_ids, WorkingDirectory=base_dir)
    
    start = time.time()
    context = orchestrator.execute(context)
    runtime = time.time() - start
    
    # Setup EntityStorageManager to write output artifacts
    sm = EntityStorageManager(base_dir=base_dir, engine_version=1)
    
    objects_to_save = context.CanonicalEntities + context.AliasLedger + context.ReviewQueue
    
    metrics = {
        "InputEvidence": context.Metrics.get("loaded_evidence_count", 0),
        "NormalizedEntities": context.Metrics.get("normalized_entity_count", 0),
        "UniqueCanonicalEntities": len(context.CanonicalEntities),
        "AliasesGenerated": len(context.AliasLedger),
        "ReviewQueueSize": len(context.ReviewQueue),
        "ValidationFailures": context.Metrics.get("validation_failures", 0),
        "ProcessingTime": runtime,
        "Errors": context.Errors
    }
    
    if objects_to_save:
        sm.save_entity_objects("canonical_db", objects_to_save, metrics)
    
    print("\n=== Benchmark Results ===")
    print(json.dumps(metrics, indent=4))
    
    metrics_path = base_dir / "EntityMetrics.json"
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=4)
        
    audit_path = base_dir / "EntityAudit.md"
    with open(audit_path, "w") as f:
        f.write("# Entity Extraction Audit\n\n")
        f.write("```json\n" + json.dumps(metrics, indent=4) + "\n```\n")
        
if __name__ == "__main__":
    run_benchmark()
