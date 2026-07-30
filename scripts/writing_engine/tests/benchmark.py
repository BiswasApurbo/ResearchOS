import json
import logging
import time
from pathlib import Path

from researchos.writing_engine.pipeline.context import WritingContext
from researchos.writing_engine.pipeline.orchestrator import WritingOrchestrator
from researchos.writing_engine.pipeline.stages import (
    ConclusionBuilderStage,
    DiscussionBuilderStage,
    DraftAssemblyStage,
    FutureDirectionsBuilderStage,
    IntroductionBuilderStage,
    LoadSynthesisAndCitationsStage,
    MethodsComparisonBuilderStage,
    RelatedWorkBuilderStage,
    ResearchGapsBuilderStage,
    ResultsComparisonBuilderStage,
)
from researchos.writing_engine.storage.manager import WritingStorageManager

logging.basicConfig(level=logging.INFO)

def run_benchmark():
    base_dir = Path("../evidence_engine/tests/test_storage").resolve()
    
    stages = [
        LoadSynthesisAndCitationsStage(),
        IntroductionBuilderStage(),
        RelatedWorkBuilderStage(),
        MethodsComparisonBuilderStage(),
        ResultsComparisonBuilderStage(),
        ResearchGapsBuilderStage(),
        DiscussionBuilderStage(),
        FutureDirectionsBuilderStage(),
        ConclusionBuilderStage(),
        DraftAssemblyStage()
    ]
    
    orchestrator = WritingOrchestrator(stages)
    context = WritingContext(
        SynthesisSectionsPath=base_dir / "SynthesisSection.parquet",
        ResearchNarrativePath=base_dir / "ResearchNarrative.parquet",
        ComparisonTablePath=base_dir / "ComparisonTable.parquet",
        ConsensusPath=base_dir / "Consensus.parquet",
        CitationPath=base_dir / "citation_output/Citation.parquet"
    )
    
    start = time.time()
    context = orchestrator.execute(context)
    runtime = time.time() - start
    
    sm = WritingStorageManager(base_dir=base_dir / "writing_output")
    
    metrics = {
        "SectionsGenerated": len(context.Draft.Sections) if context.Draft else 0,
        "TotalCharacters": len(context.Draft.assemble()) if context.Draft else 0,
        "ProcessingTime": runtime,
        "Errors": context.Errors
    }
    
    sm.save_outputs(
        draft=context.Draft,
        metrics=metrics
    )
    
    print("\n=== Benchmark Results ===")
    print(json.dumps(metrics, indent=4))
        
if __name__ == "__main__":
    run_benchmark()
