import unittest
import uuid

from researchos.gap_engine.gap.models import Provenance, TrendRecord
from researchos.gap_engine.gap.schema import TrendType
from researchos.gap_engine.validation.validator import GapValidator


class TestFaultInjection(unittest.TestCase):
    def test_missing_provenance_is_caught(self):
        # Inject bad provenance (empty list)
        trend = TrendRecord(
            TrendID=str(uuid.uuid4()),
            CanonicalEntityID="Entity1",
            TrendType=TrendType.EMERGING,
            FrequencyCount=10,
            GrowthRate=1.5,
            Timestamps=[],
            ProvenanceList=[]
        )
        
        validator = GapValidator([trend], [], [], [])
        success, errors = validator.validate()
        
        self.assertFalse(success)
        self.assertTrue(any("Missing ProvenanceList" in e for e in errors))
        
    def test_bad_provenance_tracing_caught(self):
        # Inject bad provenance (missing tracing ids)
        prov = Provenance(PDF_ID="PDF1", EvidenceID="", EntityID="", TaxonomyNode="", GraphNode="")
        
        trend = TrendRecord(
            TrendID=str(uuid.uuid4()),
            CanonicalEntityID="Entity1",
            TrendType=TrendType.EMERGING,
            FrequencyCount=10,
            GrowthRate=1.5,
            Timestamps=[],
            ProvenanceList=[prov]
        )
        
        validator = GapValidator([trend], [], [], [])
        success, errors = validator.validate()
        
        self.assertFalse(success)
        self.assertTrue(any("Empty provenance tracing" in e for e in errors))

if __name__ == "__main__":
    unittest.main()
