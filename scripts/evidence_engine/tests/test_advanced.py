from pathlib import Path

import pytest
from researchos.evidence_engine.pipeline.context import ExtractionContext
from researchos.evidence_engine.pipeline.stages import (
    EvidenceBuilderStage,
    ValidatorStage,
)
from researchos.parsing_engine.objects.enums import EvidenceType, ObjectType
from researchos.parsing_engine.objects.evidence import Evidence
from researchos.parsing_engine.objects.section import Section


@pytest.fixture
def base_context():
    return ExtractionContext(
        PDF_ID="test_pdf_002",
        ExtractorVersion=1,
        WorkingDirectory=Path("/tmp/evidence_engine")
    )

def test_duplicate_detection(base_context):
    stage = ValidatorStage()
    
    # Mock some existing extracted evidence with a duplicate
    base_context.ExtractedEvidence = [
        Evidence(
            ObjectID="1", SourceObjectID="s1", PDF_ID="test_pdf",
            EvidenceType=EvidenceType.METHOD, EvidenceText="Duplicate Text",
            Confidence=0.9, ParserVersion=1, PageNumber=1, ParentID="valid_parent",
            ExtractionMethod="Test", ExtractorVersion=1
        ),
        Evidence(
            ObjectID="2", SourceObjectID="s2", PDF_ID="test_pdf",
            EvidenceType=EvidenceType.METHOD, EvidenceText="Duplicate Text",
            Confidence=0.8, ParserVersion=1, PageNumber=1, ParentID="valid_parent",
            ExtractionMethod="Test", ExtractorVersion=1
        )
    ]
    
    # Supply valid parents to bypass parent chain checks
    base_context.ParsedObjects = {
        ObjectType.SECTION.value: [Section(ObjectID="valid_parent", PDF_ID="test", PageNumber=1, Confidence=1.0, ParserVersion=1, title="Test")],
        ObjectType.SENTENCE.value: [
            Section(ObjectID="s1", PDF_ID="test", PageNumber=1, Confidence=1.0, ParserVersion=1, title="Test"),
            Section(ObjectID="s2", PDF_ID="test", PageNumber=1, Confidence=1.0, ParserVersion=1, title="Test")
        ]
    }
    
    ctx = stage.run(base_context)
    assert len(ctx.ExtractedEvidence) == 1
    assert "Duplicate evidence: 2" in ctx.Metrics["validation_failures"]

def test_orphan_prevention(base_context):
    stage = ValidatorStage()
    
    # Evidence points to a ParentID that doesn't exist
    base_context.ExtractedEvidence = [
        Evidence(
            ObjectID="1", SourceObjectID="s1", PDF_ID="test_pdf",
            EvidenceType=EvidenceType.METHOD, EvidenceText="Unique Text",
            Confidence=0.9, ParserVersion=1, PageNumber=1, ParentID="missing_parent",
            ExtractionMethod="Test", ExtractorVersion=1
        )
    ]
    
    base_context.ParsedObjects = {
        ObjectType.SENTENCE.value: [
            Section(ObjectID="s1", PDF_ID="test", PageNumber=1, Confidence=1.0, ParserVersion=1, title="Test")
        ]
    }
    
    ctx = stage.run(base_context)
    assert len(ctx.ExtractedEvidence) == 0
    assert "Broken parent chain: 1" in ctx.Metrics["validation_failures"]

def test_fault_injection():
    # Test that a failing stage catches its exception gracefully and sets the error
    stage = EvidenceBuilderStage()
    ctx = ExtractionContext(PDF_ID="test", ExtractorVersion=1, WorkingDirectory=Path("/tmp"))
    
    # Inject bad data type that triggers an exception
    ctx.Metrics["classified_candidates"] = "Not a list, this will crash the loop"
    
    result = stage.run(ctx)
    assert len(result.Errors) > 0
    assert "crashed" in result.Errors[0]
