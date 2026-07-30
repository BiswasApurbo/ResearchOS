from pathlib import Path

import pytest
from researchos.parsing_engine.pipeline.context import ParseContext
from researchos.parsing_engine.pipeline.orchestrator import PipelineOrchestrator
from researchos.parsing_engine.pipeline.stage import PipelineStage
from researchos.parsing_engine.pipeline.stages import (
    ConfidenceScoringStage,
    DocumentClassificationStage,
    IntegrityCheckStage,
)


class FailingStage(PipelineStage):
    @property
    def stage_name(self) -> str: return "FailingStage"
    @property
    def version(self) -> int: return 1
    @property
    def supported_inputs(self) -> list: return []
    @property
    def produced_outputs(self) -> list: return []
    def validate(self, context: ParseContext) -> bool: return True
    def run(self, context: ParseContext) -> ParseContext:
        context.add_error("Intentional Failure")
        return context

@pytest.fixture
def empty_context():
    return ParseContext(
        PDF_ID="test_pdf_id",
        ParserVersion=1,
        InputPath=Path("dummy.pdf"),
        WorkingDirectory=Path("/tmp")
    )

def test_pipeline_execution_order(empty_context):
    stages = [IntegrityCheckStage(), DocumentClassificationStage(), ConfidenceScoringStage()]
    orchestrator = PipelineOrchestrator(stages)
    result = orchestrator.execute(empty_context)
    
    assert "IntegrityCheck" in result.Timing
    assert "DocumentClassification" in result.Timing
    assert "ConfidenceScoring" in result.Timing
    
    assert result.Flags.get("integrity_passed") == True
    assert result.Metrics.get("layout_type") == "2-column"
    assert result.Confidence == 0.95

def test_pipeline_resume(empty_context):
    stages = [IntegrityCheckStage(), DocumentClassificationStage(), ConfidenceScoringStage()]
    orchestrator = PipelineOrchestrator(stages)
    # Resume from DocumentClassification
    result = orchestrator.execute(empty_context, start_stage="DocumentClassification")
    
    assert result.Timing["IntegrityCheck_skipped"] == 0.0
    assert "DocumentClassification" in result.Timing
    assert "ConfidenceScoring" in result.Timing
    
    # Since IntegrityCheck was skipped, flag shouldn't be set
    assert "integrity_passed" not in result.Flags
    assert result.Confidence == 0.95

def test_pipeline_failure_handling(empty_context):
    stages = [IntegrityCheckStage(), FailingStage(), ConfidenceScoringStage()]
    orchestrator = PipelineOrchestrator(stages)
    result = orchestrator.execute(empty_context)
    
    assert "IntegrityCheck" in result.Timing
    assert "Intentional Failure" in result.Errors
    # Should halt before ConfidenceScoring
    assert "ConfidenceScoring" not in result.Timing
