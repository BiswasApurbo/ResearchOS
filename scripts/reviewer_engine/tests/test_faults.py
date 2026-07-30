from researchos.reviewer_engine.pipeline.context import ReviewerContext
from researchos.reviewer_engine.pipeline.stages import (
    CitationValidationStage,
    HallucinationDetectionStage,
)


def test_hallucination_detection():
    stage = HallucinationDetectionStage()
    context = ReviewerContext()
    context.DraftContent = "This model achieves 99.99 accuracy on the dataset."
    context.Evidence = [{"Text": "This model achieves 95.5 accuracy on the dataset."}]
    
    # Run the stage
    context = stage.run(context)
    
    # The text contains 99.99 which is not in the Evidence.
    assert len(context.UnsupportedClaims) > 0
    assert context.UnsupportedClaims[0].ExtractedString == "99.99"
    assert any(i.IssueType == "HallucinatedNumber" for i in context.Issues)

def test_citation_validation():
    stage = CitationValidationStage()
    context = ReviewerContext()
    context.DraftContent = "This is a fact [@FakeCitation]."
    context.Citations = [{"CitationKey": "RealCitation"}]
    
    context = stage.run(context)
    
    assert any(i.IssueType == "MissingCitation" for i in context.Issues)
