import logging
import time
from pathlib import Path

from researchos.reviewer_engine.pipeline.context import ReviewerContext
from researchos.reviewer_engine.pipeline.orchestrator import ReviewerOrchestrator
from researchos.reviewer_engine.pipeline.stages import (
    CitationValidationStage,
    ConsistencyStage,
    EvidenceCoverageStage,
    HallucinationDetectionStage,
    LoadReviewStage,
    QualityScoringStage,
    ReportGenerationStage,
    StructureReviewStage,
)
from researchos.reviewer_engine.storage.manager import ReviewerStorageManager

logging.basicConfig(level=logging.INFO)

def run_benchmark():
    base_dir = Path("../evidence_engine/tests/test_storage").resolve()
    
    stages = [
        LoadReviewStage(),
        CitationValidationStage(),
        EvidenceCoverageStage(),
        HallucinationDetectionStage(),
        ConsistencyStage(),
        StructureReviewStage(),
        QualityScoringStage(),
        ReportGenerationStage()
    ]
    
    orchestrator = ReviewerOrchestrator(stages)
    context = ReviewerContext(
        WritingOutputDir=base_dir / "writing_output",
        CitationOutputDir=base_dir / "citation_output",
        EvidencePath=base_dir / "Evidence.parquet",
        EntityPath=base_dir / "CanonicalEntity.parquet"
    )
    
    start = time.time()
    context = orchestrator.execute(context)
    runtime = time.time() - start
    
    sm = ReviewerStorageManager(base_dir=base_dir / "review_output")
    sm.save_outputs(context)
    
    print("\n=== Benchmark Results ===")
    if context.Score:
        print(f"Overall Score: {context.Score.OverallScore}")
    print(f"Total Issues: {len(context.Issues)}")
    print(f"Total Unsupported Claims: {len(context.UnsupportedClaims)}")
        
if __name__ == "__main__":
    run_benchmark()
