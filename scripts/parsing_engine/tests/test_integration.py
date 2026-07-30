from pathlib import Path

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


def create_dummy_pdf(path: Path):
    import fitz
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    # Title
    page.insert_text(fitz.Point(100, 50), "Dummy Scientific Paper", fontsize=16)
    # Abstract Section
    page.insert_text(fitz.Point(50, 100), "Abstract", fontsize=14)
    page.insert_text(fitz.Point(50, 130), "This is the first sentence of the abstract. This is the second sentence.", fontsize=10)
    # Introduction Section
    page.insert_text(fitz.Point(50, 200), "1. Introduction", fontsize=14)
    page.insert_text(fitz.Point(50, 230), "Welcome to the introduction. It has multiple sentences. We evaluate performance.", fontsize=10)
    # References Section
    page.insert_text(fitz.Point(50, 300), "References", fontsize=14)
    page.insert_text(fitz.Point(50, 330), "[1] A. Einstein, \"Relativity\", 1905.", fontsize=10)
    
    doc.save(path)
    doc.close()

def test_full_pipeline_integration(tmp_path):
    pdf_path = tmp_path / "test_paper.pdf"
    create_dummy_pdf(pdf_path)
    
    context = ParseContext(
        PDF_ID="pdf_integration_123",
        ParserVersion=1,
        InputPath=pdf_path,
        WorkingDirectory=tmp_path
    )
    
    stages = [
        IntegrityCheckStage(), DocumentClassificationStage(), LayoutDetectionStage(),
        StructureRecoveryStage(), ReadingOrderStage(), MetadataExtractionStage(),
        TextExtractionStage(), SectionDetectionStage(), ObjectConstructionStage(),
        ConfidenceScoringStage()
    ]
    
    orchestrator = PipelineOrchestrator(stages)
    result = orchestrator.execute(context)
    
    assert len(result.Errors) == 0, f"Pipeline failed: {result.Errors}"
    assert len(result.IntermediateObjects) > 0
    
    # Save to storage
    manager = StorageManager(base_dir=tmp_path, parser_version=1)
    manifest = ParseManifestRecord(
        PDF_ID="pdf_integration_123", ParserVersion=1, Status=ParseStatus.SUCCESS,
        ParseTime=1.0, Pages=1, OCRUsed=False, Figures=0, Tables=0, Equations=0,
        References=0, Warnings="", Checksum="dummy", FailureReason="", ParserHash="hash"
    )
    manager.save_parsed_objects("pdf_integration_123", result.IntermediateObjects, manifest)
    
    # Check output
    output_dir = tmp_path / "pdf_integration_123_v1"
    assert output_dir.exists()
    assert (output_dir / "manifest.csv").exists()
    assert (output_dir / "Document.parquet").exists()
    assert (output_dir / "Paragraph.parquet").exists()
    assert (output_dir / "Sentence.parquet").exists()
    assert (output_dir / "Reference.parquet").exists()
    
    # Check recovery
    report = manager.recover("pdf_integration_123", 1)
    assert report.RecoverySuccessful
    assert not report.DetectedIssues
