from pathlib import Path

import pytest
from researchos.entity_engine.pipeline.context import ResolutionContext
from researchos.entity_engine.pipeline.stages import (
    AliasResolutionStage,
    CanonicalEntityStage,
    NormalizationStage,
    ValidatorStage,
)


@pytest.fixture
def mock_context():
    ctx = ResolutionContext(
        PDF_ID=["test_doc"],
        WorkingDirectory=Path("/tmp")
    )
    ctx.InputEvidence = [
        {
            "ObjectID": "ev1",
            "PDF_ID": "test_doc",
            "EvidenceType": "Method",
            "EvidenceText": "ResNet50",
            "PageNumber": 1,
            "Confidence": 0.9,
            "ParentID": "sent1"
        },
        {
            "ObjectID": "ev2",
            "PDF_ID": "test_doc",
            "EvidenceType": "Method",
            "EvidenceText": "ResNet-50",
            "PageNumber": 1,
            "Confidence": 0.95,
            "ParentID": "sent2"
        },
        {
            "ObjectID": "ev3",
            "PDF_ID": "test_doc",
            "EvidenceType": "Dataset",
            "EvidenceText": "HAM10000 dataset",
            "PageNumber": 2,
            "Confidence": 0.8,
            "ParentID": "sent3"
        }
    ]
    return ctx

def test_normalization_and_alias_resolution(mock_context):
    norm_stage = NormalizationStage()
    ctx = norm_stage.run(mock_context)
    
    assert len(ctx.NormalizedEntities) == 3
    
    # Text should be lowercase and alphanum only
    assert ctx.NormalizedEntities[0]["_normalized_text"] == "resnet50"
    assert ctx.NormalizedEntities[1]["_normalized_text"] == "resnet 50"
    assert ctx.NormalizedEntities[2]["_normalized_text"] == "ham10000 dataset"
    
    alias_stage = AliasResolutionStage(exact_only=False, max_distance=1)
    ctx = alias_stage.run(ctx)
    
    # With token count blocking, "resnet50" (1 token) and "resnet 50" (2 tokens)
    # will not cluster together, yielding 3 separate clusters.
    assert len(ctx.AliasClusters) == 3
    
    canonical_stage = CanonicalEntityStage()
    ctx = canonical_stage.run(ctx)
    
    assert len(ctx.CanonicalEntities) == 3
    assert len(ctx.AliasLedger) == 3
    assert len(ctx.ReviewQueue) == 0 # Edit distance of 1 should flag for review
    
def test_validator_stage(mock_context):
    norm_stage = NormalizationStage()
    alias_stage = AliasResolutionStage(exact_only=False, max_distance=1)
    canonical_stage = CanonicalEntityStage()
    val_stage = ValidatorStage()
    
    ctx = norm_stage.run(mock_context)
    ctx = alias_stage.run(ctx)
    ctx = canonical_stage.run(ctx)
    ctx = val_stage.run(ctx)
    
    assert ctx.Metrics["validation_failures"] == 0
    assert len(ctx.Errors) == 0

def test_orphan_validation(mock_context):
    norm_stage = NormalizationStage()
    alias_stage = AliasResolutionStage()
    canonical_stage = CanonicalEntityStage()
    val_stage = ValidatorStage()
    
    ctx = norm_stage.run(mock_context)
    ctx = alias_stage.run(ctx)
    ctx = canonical_stage.run(ctx)
    
    # Break the source evidence
    ctx.InputEvidence = []
    ctx = val_stage.run(ctx)
    
    assert ctx.Metrics["validation_failures"] == 6 # 3 Canonical, 3 Aliases
    assert len(ctx.Errors) == 1
