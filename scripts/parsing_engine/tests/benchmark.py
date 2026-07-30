import time
from pathlib import Path

import requests
from researchos.parsing_engine.models import ParseManifestRecord, ParseStatus
from researchos.parsing_engine.pipeline.context import ParseContext
from researchos.parsing_engine.pipeline.orchestrator import PipelineOrchestrator
from researchos.parsing_engine.pipeline.stages import (
    ConfidenceScoringStage,
    DocumentClassificationStage,
    IntegrityCheckStage,
    LayoutDetectionStage,
    MetadataExtractionStage,
    ObjectConstructionStage,
    ReadingOrderStage,
    SectionDetectionStage,
    StructureRecoveryStage,
    TextExtractionStage,
)
from researchos.parsing_engine.storage.manager import StorageManager
from tqdm import tqdm

ARXIV_IDS = [
    "2401.00001", "2401.00002", "2401.00003", "2401.00004", "2401.00005",
    "2401.00006", "2401.00007", "2401.00008", "2401.00009", "2401.00010",
    "2401.00011", "2401.00012", "2401.00013", "2401.00014", "2401.00015",
    "2401.00016", "2401.00017", "2401.00018", "2401.00019", "2401.00020"
]

def download_pdfs(output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_paths = []
    for arxiv_id in ARXIV_IDS:
        pdf_path = output_dir / f"{arxiv_id}.pdf"
        pdf_paths.append(pdf_path)
        if not pdf_path.exists():
            url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
            print(f"Downloading {arxiv_id}...")
            response = requests.get(url, stream=True)
            if response.status_code == 200:
                with open(pdf_path, 'wb') as f:
                    f.writelines(response.iter_content(1024))
            time.sleep(1) # Be nice to arXiv
    return pdf_paths

def run_benchmark():
    test_data_dir = Path("tests/test_data")
    pdf_paths = download_pdfs(test_data_dir)
    storage_dir = Path("tests/test_storage")
    
    stages = [
        IntegrityCheckStage(), DocumentClassificationStage(), LayoutDetectionStage(),
        StructureRecoveryStage(), ReadingOrderStage(), MetadataExtractionStage(),
        TextExtractionStage(), SectionDetectionStage(), ObjectConstructionStage(),
        ConfidenceScoringStage()
    ]
    orchestrator = PipelineOrchestrator(stages)
    manager = StorageManager(base_dir=storage_dir, parser_version=2)
    
    stats = {
        "total_time": 0,
        "docs": 0,
        "sections": 0,
        "paragraphs": 0,
        "sentences": 0,
        "references": 0,
        "failures": 0
    }
    
    print("Running pipeline on 20 PDFs...")
    for pdf_path in tqdm(pdf_paths):
        if not pdf_path.exists():
            stats["failures"] += 1
            continue
            
        context = ParseContext(
            PDF_ID=pdf_path.stem,
            ParserVersion=2,
            InputPath=pdf_path,
            WorkingDirectory=storage_dir
        )
        
        start_time = time.time()
        result = orchestrator.execute(context)
        end_time = time.time()
        
        if result.Errors:
            print(f"Failed {pdf_path.name}: {result.Errors}")
            stats["failures"] += 1
            continue
            
        stats["total_time"] += (end_time - start_time)
        stats["docs"] += 1
        
        counts = {}
        for obj in result.IntermediateObjects:
            obj_type = obj.ObjectType.value
            counts[obj_type] = counts.get(obj_type, 0) + 1
            
        stats["sections"] += counts.get("Section", 0)
        stats["paragraphs"] += counts.get("Paragraph", 0)
        stats["sentences"] += counts.get("Sentence", 0)
        stats["references"] += counts.get("Reference", 0)
        
        manifest = ParseManifestRecord(
            PDF_ID=pdf_path.stem, ParserVersion=2, Status=ParseStatus.SUCCESS,
            ParseTime=end_time - start_time, Pages=result.Metrics.get("page_count", 0),
            OCRUsed=False, Figures=0, Tables=0, Equations=0, References=counts.get("Reference", 0),
            Warnings="", Checksum="", FailureReason="", ParserHash=""
        )
        manager.save_parsed_objects(pdf_path.stem, result.IntermediateObjects, manifest)

    print("\n=== Benchmark Results ===")
    print(f"Successfully Parsed: {stats['docs']} / {len(ARXIV_IDS)}")
    print(f"Failures: {stats['failures']}")
    if stats["docs"] > 0:
        print(f"Average Parse Time: {stats['total_time'] / stats['docs']:.2f}s per document")
    print(f"Total Sections Extracted: {stats['sections']}")
    print(f"Total Paragraphs Extracted: {stats['paragraphs']}")
    print(f"Total Sentences Extracted: {stats['sentences']}")
    print(f"Total References Extracted: {stats['references']}")

if __name__ == '__main__':
    run_benchmark()
