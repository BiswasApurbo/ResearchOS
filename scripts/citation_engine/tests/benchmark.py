import json
import logging
import time
from pathlib import Path

from researchos.citation_engine.pipeline.context import CitationContext
from researchos.citation_engine.pipeline.orchestrator import CitationOrchestrator
from researchos.citation_engine.pipeline.stages import (
    APAStage,
    AuthorNormalizationStage,
    BibTeXStage,
    CitationFormattingStage,
    CitationKeyStage,
    DuplicateResolutionStage,
    IEEEStage,
    LoadMetadataStage,
    ValidationStage,
)
from researchos.citation_engine.storage.manager import CitationStorageManager

logging.basicConfig(level=logging.INFO)

def run_benchmark():
    base_dir = Path("../evidence_engine/tests/test_storage").resolve()
    
    # Check if metadata exists, otherwise mock it.
    metadata_path = base_dir / "PaperMetadata.csv"
    if not metadata_path.exists():
        print(f"Mocking {metadata_path} for tests...")
        import pandas as pd
        mock_data = [
            {"PaperID": "2401.00001_v2", "DOI": "10.1234/test1", "Title": "Attention is All You Need", "Authors": "Vaswani, Ashish, Shazeer, Noam, Parmar, Niki", "Year": 2017, "Venue": "NeurIPS"},
            {"PaperID": "2401.00002_v2", "DOI": "10.1234/test2", "Title": "BERT: Pre-training of Deep Bidirectional Transformers", "Authors": "Devlin, Jacob, Chang, Ming-Wei, Lee, Kenton, Toutanova, Kristina", "Year": 2018, "Venue": "NAACL"}
        ]
        pd.DataFrame(mock_data).to_csv(metadata_path, index=False)
    
    stages = [
        LoadMetadataStage(),
        AuthorNormalizationStage(),
        DuplicateResolutionStage(),
        CitationKeyStage(),
        CitationFormattingStage(),
        BibTeXStage(),
        IEEEStage(),
        APAStage(),
        ValidationStage()
    ]
    
    orchestrator = CitationOrchestrator(stages)
    context = CitationContext(
        MetadataCSVPath=metadata_path
    )
    
    start = time.time()
    context = orchestrator.execute(context)
    runtime = time.time() - start
    
    sm = CitationStorageManager(base_dir=base_dir / "citation_output")
    
    metrics = {
        "CitationsGenerated": len(context.Citations),
        "CitationGraphEdges": len(context.CitationGraph),
        "ProcessingTime": runtime,
        "Errors": context.Errors
    }
    
    sm.save_outputs(
        citations=context.Citations,
        graph=context.CitationGraph,
        metrics=metrics
    )
    
    print("\n=== Benchmark Results ===")
    print(json.dumps(metrics, indent=4))
        
if __name__ == "__main__":
    run_benchmark()
