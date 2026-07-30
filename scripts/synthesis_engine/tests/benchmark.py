import json
import logging
import time
from pathlib import Path

from researchos.synthesis_engine.pipeline.context import SynthesisContext
from researchos.synthesis_engine.pipeline.orchestrator import PipelineOrchestrator
from researchos.synthesis_engine.pipeline.stages import (
    ComparisonBuilderStage,
    ConsensusStage,
    ContradictionMergeStage,
    EvidenceChainStage,
    GapIntegrationStage,
    LoadEvidenceStage,
    NarrativeBuilderStage,
    ThemeGroupingStage,
    ValidationStage,
)
from researchos.synthesis_engine.storage.manager import SynthesisStorageManager

logging.basicConfig(level=logging.INFO)

def run_benchmark():
    base_dir = Path("../evidence_engine/tests/test_storage").resolve()
    
    # Locate all PDFs that have Evidence.parquet
    pdf_ids = []
    evidence_paths = []
    if base_dir.exists():
        for d in base_dir.iterdir():
            if d.is_dir() and (d / "Evidence.parquet").exists():
                pdf_ids.append(d.name)
                evidence_paths.append(d / "Evidence.parquet")
                
    if not pdf_ids:
        print("No Evidence.parquet found. Using mock for CI/CD.")
        return
        
    print(f"Running Synthesis Extraction on {len(pdf_ids)} PDFs...")
    
    stages = [
        LoadEvidenceStage(),
        ThemeGroupingStage(),
        ConsensusStage(),
        ContradictionMergeStage(),
        GapIntegrationStage(),
        ComparisonBuilderStage(),
        NarrativeBuilderStage(),
        EvidenceChainStage(),
        ValidationStage()
    ]
    
    orchestrator = PipelineOrchestrator(stages)
    context = SynthesisContext(
        EvidenceParquetPaths=evidence_paths,
        EntityParquetPath=base_dir / "entities_canonical_db_v1/CanonicalEntity.parquet",
        GraphEdgesPath=Path("../graph_engine/test_storage/graph_output/Edges.parquet"),
        TaxonomyNodesPath=Path("../taxonomy_engine/test_storage/taxonomy_output/TaxonomyNodes.parquet"),
        ContradictionPath=Path("../contradiction_engine/test_storage/contradiction_output/Contradiction.parquet"),
        GapPath=Path("../gap_engine/test_storage/gap_output/Gap.parquet")
    )
    
    start = time.time()
    context = orchestrator.execute(context)
    runtime = time.time() - start
    
    sm = SynthesisStorageManager(base_dir=base_dir, engine_version=1)
    
    metrics = {
        "SynthesisSections": len(context.SynthesisSections),
        "ConsensusRecords": len(context.ConsensusRecords),
        "ComparisonTables": len(context.ComparisonTables),
        "ResearchNarratives": len(context.ResearchNarratives),
        "EvidenceChains": len(context.EvidenceChains),
        "ProcessingTime": runtime,
        "Errors": context.Errors
    }
    
    sm.save_outputs(
        synthesis=context.SynthesisSections,
        consensus=context.ConsensusRecords,
        comparison=context.ComparisonTables,
        narrative=context.ResearchNarratives,
        chains=context.EvidenceChains,
        metrics=metrics
    )
    
    print("\n=== Benchmark Results ===")
    print(json.dumps(metrics, indent=4))
        
if __name__ == "__main__":
    run_benchmark()
