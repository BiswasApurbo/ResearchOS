from researchos.entity_engine.objects.canonical_entity import EntityBase


class EntityReviewRecord(EntityBase):
    ObjectType: str = "EntityReviewQueue"
    CandidateA_ID: str
    CandidateB_ID: str
    CandidateA_Text: str
    CandidateB_Text: str
    SimilarityScore: float
    Reason: str
    SuggestedMerge: bool = False
    Status: str = "PENDING_REVIEW"
    Confidence: float = 0.5
