import unittest
import uuid

from researchos.contradiction_engine.contradiction.models import (
    ConflictRecord,
    Provenance,
)
from researchos.contradiction_engine.contradiction.schema import ConflictType, Polarity
from researchos.contradiction_engine.validation.validator import ContradictionValidator


class TestFaultInjection(unittest.TestCase):
    def test_missing_provenance_is_caught(self):
        # Inject bad provenance (missing EvidenceID)
        bad_prov1 = Provenance(EvidenceID="", SentenceID="S1", ParagraphID="P1", SectionID="Sec1", PDF_ID="PDF1")
        bad_prov2 = Provenance(EvidenceID="Ev2", SentenceID="S2", ParagraphID="P2", SectionID="Sec2", PDF_ID="PDF2")
        
        conflict = ConflictRecord(
            ConflictID=str(uuid.uuid4()),
            CanonicalEntityID="Entity1",
            Polarity=Polarity.CONTRADICTION,
            ConflictType=ConflictType.SEMANTIC,
            LeftProvenance=bad_prov1,
            RightProvenance=bad_prov2,
            LeftClaim="Claim 1",
            RightClaim="Claim 2"
        )
        
        validator = ContradictionValidator([conflict], [])
        success, errors = validator.validate()
        
        self.assertFalse(success)
        self.assertTrue(any("Missing EvidenceID" in e for e in errors))
        
    def test_self_conflict_is_caught(self):
        # Same PDF ID for left and right
        prov1 = Provenance(EvidenceID="Ev1", SentenceID="S1", ParagraphID="P1", SectionID="Sec1", PDF_ID="PDF1")
        prov2 = Provenance(EvidenceID="Ev2", SentenceID="S2", ParagraphID="P2", SectionID="Sec2", PDF_ID="PDF1")
        
        conflict = ConflictRecord(
            ConflictID=str(uuid.uuid4()),
            CanonicalEntityID="Entity1",
            Polarity=Polarity.CONTRADICTION,
            ConflictType=ConflictType.SEMANTIC,
            LeftProvenance=prov1,
            RightProvenance=prov2,
            LeftClaim="Claim 1",
            RightClaim="Claim 2"
        )
        
        validator = ContradictionValidator([conflict], [])
        success, errors = validator.validate()
        
        self.assertFalse(success)
        self.assertTrue(any("Self-conflict detected" in e for e in errors))

if __name__ == "__main__":
    unittest.main()
