import uuid
from pathlib import Path

import pytest
from researchos.evidence_engine.pipeline.context import ExtractionContext
from researchos.evidence_engine.pipeline.stages import (
    ConfidenceScorerStage,
    EvidenceBuilderStage,
    EvidenceCandidateGeneratorStage,
    EvidenceClassifierStage,
    NormalizerStage,
    SectionResolverStage,
    ValidatorStage,
)
from researchos.parsing_engine.objects.enums import EvidenceType, ObjectType


@pytest.fixture
def mock_context():
    context = ExtractionContext(
        PDF_ID="test_pdf_001",
        ExtractorVersion=1,
        WorkingDirectory=Path("/tmp/evidence_engine")
    )
    
    # Mocking parsed objects
    from researchos.parsing_engine.objects.paragraph import Paragraph
    from researchos.parsing_engine.objects.section import Section
    from researchos.parsing_engine.objects.sentence import Sentence
    
    sec_id = str(uuid.uuid4())
    p_id = str(uuid.uuid4())
    
    sec = Section(ObjectID=sec_id, PDF_ID="test_pdf_001", PageNumber=1, Confidence=1.0, ParserVersion=1, title="Methodology")
    para = Paragraph(ObjectID=p_id, ParentID=sec_id, PDF_ID="test_pdf_001", PageNumber=1, Confidence=1.0, ParserVersion=1)
    
    s1 = Sentence(ObjectID=str(uuid.uuid4()), ParentID=p_id, PDF_ID="test_pdf_001", PageNumber=1, Confidence=1.0, ParserVersion=1, text="We propose a novel architecture to solve this.")
    s2 = Sentence(ObjectID=str(uuid.uuid4()), ParentID=p_id, PDF_ID="test_pdf_001", PageNumber=1, Confidence=1.0, ParserVersion=1, text="The results show that our model outperforms baselines by 10%.")
    s3 = Sentence(ObjectID=str(uuid.uuid4()), ParentID=p_id, PDF_ID="test_pdf_001", PageNumber=1, Confidence=1.0, ParserVersion=1, text="Short text.")
    
    context.ParsedObjects = {
        ObjectType.SECTION.value: [sec],
        ObjectType.PARAGRAPH.value: [para],
        ObjectType.SENTENCE.value: [s1, s2, s3]
    }
    return context

def test_section_resolver(mock_context):
    stage = SectionResolverStage()
    ctx = stage.run(mock_context)
    
    assert not ctx.Errors
    resolved = ctx.Metrics.get("resolved_sentences", [])
    assert len(resolved) == 3
    assert resolved[0]["_resolved_section"] == "Methodology"

def test_candidate_generator(mock_context):
    mock_context = SectionResolverStage().run(mock_context)
    stage = EvidenceCandidateGeneratorStage()
    ctx = stage.run(mock_context)
    
    assert not ctx.Errors
    assert len(ctx.ExtractedCandidates) == 2 # s3 is too short (len <= 5 words)

def test_classifier_and_normalizer(mock_context):
    mock_context = SectionResolverStage().run(mock_context)
    mock_context = EvidenceCandidateGeneratorStage().run(mock_context)
    
    classifier = EvidenceClassifierStage()
    normalizer = NormalizerStage()
    
    ctx = classifier.run(mock_context)
    ctx = normalizer.run(ctx)
    
    assert not ctx.Errors
    classified = ctx.Metrics["classified_candidates"]
    assert len(classified) == 2
    
    types = [c.Metadata["EvidenceType"] for c in classified]
    assert EvidenceType.CONTRIBUTION in types
    assert EvidenceType.EXPERIMENTAL_RESULT in types

def test_full_extraction_pipeline(mock_context):
    stages = [
        SectionResolverStage(),
        EvidenceCandidateGeneratorStage(),
        EvidenceClassifierStage(),
        NormalizerStage(),
        ConfidenceScorerStage(),
        EvidenceBuilderStage(),
        ValidatorStage()
    ]
    
    ctx = mock_context
    for stage in stages:
        ctx = stage.run(ctx)
        
    assert not ctx.Errors
    assert len(ctx.ExtractedEvidence) == 2
    
    ev1, ev2 = ctx.ExtractedEvidence
    assert ev1.SectionName == "Methodology"
    assert ev1.Confidence > 0.8
    assert ev1.ParentID is not None
