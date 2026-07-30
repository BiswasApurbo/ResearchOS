import json
import time
from pathlib import Path

from researchos.evidence_engine.pipeline.context import ExtractionContext
from researchos.evidence_engine.pipeline.orchestrator import PipelineOrchestrator
from researchos.evidence_engine.pipeline.stages import (
    ConfidenceScorerStage,
    EvidenceBuilderStage,
    EvidenceCandidateGeneratorStage,
    EvidenceClassifierStage,
    NormalizerStage,
    ObjectLoaderStage,
    SectionResolverStage,
    ValidatorStage,
)
from researchos.parsing_engine.models import ParseManifestRecord, ParseStatus
from researchos.parsing_engine.storage.manager import StorageManager
from tqdm import tqdm


def run_benchmark():
    # Use existing test data from parsing_engine
    parsing_engine_path = Path("../parsing_engine/tests/test_storage")
    evidence_storage_dir = Path("tests/test_storage")
    evidence_storage_dir.mkdir(parents=True, exist_ok=True)
    
    stages = [
        ObjectLoaderStage(), SectionResolverStage(), EvidenceCandidateGeneratorStage(),
        EvidenceClassifierStage(), NormalizerStage(), ConfidenceScorerStage(),
        EvidenceBuilderStage(), ValidatorStage()
    ]
    orchestrator = PipelineOrchestrator(stages)
    storage_manager = StorageManager(base_dir=evidence_storage_dir, parser_version=2)
    
    # We will load from parsing_engine's storage, which is in ../parsing_engine/tests/test_storage
    # The loader stage uses storage_manager, but wait, loader stage needs the parsing_engine storage path.
    # We can inject a read-only StorageManager for parsing into the context.
    parsing_storage_manager = StorageManager(base_dir=parsing_engine_path, parser_version=2)
    
    stats = {
        "total_time": 0,
        "docs": 0,
        "evidence_extracted": 0,
        "candidates_extracted": 0,
        "validation_failures": 0,
        "failures": 0
    }
    
    metrics_records = []
    manifest_records = []
    
    # Find all PDFs parsed in parsing_engine
    parsed_dirs = list(parsing_engine_path.glob("*_v2"))
    pdf_ids = [d.name.replace("_v2", "") for d in parsed_dirs if d.is_dir()]
    
    if not pdf_ids:
        print("No parsed PDFs found. Please run parsing_engine benchmark first.")
        return
        
    print(f"Running evidence extraction on {len(pdf_ids)} parsed PDFs...")
    
    for pdf_id in tqdm(pdf_ids):
        context = ExtractionContext(
            PDF_ID=pdf_id,
            ExtractorVersion=1,
            WorkingDirectory=evidence_storage_dir
        )
        context.Metrics["storage_manager"] = parsing_storage_manager
        
        start_time = time.time()
        result = orchestrator.execute(context)
        end_time = time.time()
        
        if result.Errors:
            print(f"Failed {pdf_id}: {result.Errors}")
            stats["failures"] += 1
            continue
            
        stats["total_time"] += (end_time - start_time)
        stats["docs"] += 1
        stats["evidence_extracted"] += len(result.ExtractedEvidence)
        stats["candidates_extracted"] += len(result.ExtractedCandidates)
        stats["validation_failures"] += len(result.Metrics.get("validation_failures", []))
        
        # Save output via evidence_storage_dir StorageManager
        # We need a dummy parse_manifest just to satisfy the API
        manifest = ParseManifestRecord(
            PDF_ID=pdf_id, ParserVersion=2, Status=ParseStatus.SUCCESS,
            ParseTime=end_time - start_time, Pages=0, OCRUsed=False, Figures=0, Tables=0,
            Equations=0, References=0, Warnings="", Checksum="", FailureReason="", ParserHash=""
        )
        storage_manager.save_parsed_objects(pdf_id, result.ExtractedEvidence + result.ExtractedCandidates, manifest)
        
        # Track Extraction Metrics
        metrics_records.append({
            "PDF_ID": pdf_id,
            "Runtime": end_time - start_time,
            "EvidenceCount": len(result.ExtractedEvidence),
            "CandidateCount": len(result.ExtractedCandidates),
            "ValidationFailures": len(result.Metrics.get("validation_failures", []))
        })
        
        # Track Extraction Manifest
        manifest_records.append(f"{pdf_id},1,SUCCESS,{len(result.ExtractedEvidence)},{len(result.ExtractedCandidates)}")

    # Write ExtractionMetrics.json
    with open(evidence_storage_dir / "ExtractionMetrics.json", "w") as f:
        json.dump(metrics_records, f, indent=4)
        
    # Write ExtractionManifest.csv
    with open(evidence_storage_dir / "ExtractionManifest.csv", "w") as f:
        f.write("PDF_ID,ExtractorVersion,Status,EvidenceCount,CandidateCount\n")
        f.write("\n".join(manifest_records))
        
    # Write ExtractionAudit.md
    with open(evidence_storage_dir / "ExtractionAudit.md", "w") as f:
        f.write("# Extraction Audit Report\n\n")
        f.write(f"- Total Docs Processed: {stats['docs']}\n")
        f.write(f"- Total Runtime: {stats['total_time']:.2f}s\n")
        f.write(f"- Total Evidence Extracted: {stats['evidence_extracted']}\n")
        f.write(f"- Total Claim Candidates: {stats['candidates_extracted']}\n")
        f.write(f"- Total Validation Failures (Low Confidence/Orphans): {stats['validation_failures']}\n")
        
    print("\n=== Benchmark Results ===")
    print(f"Successfully Extracted: {stats['docs']} / {len(pdf_ids)}")
    print(f"Total Evidence Extracted: {stats['evidence_extracted']}")
    print(f"Total Candidates Generated: {stats['candidates_extracted']}")
    print(f"Validation Failures: {stats['validation_failures']}")

if __name__ == '__main__':
    run_benchmark()
