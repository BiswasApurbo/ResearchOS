
from researchos.gap_engine.gap.models import (
    FutureWorkRecord,
    GapRecord,
    OpportunityRecord,
    TrendRecord,
)


class GapValidator:
    def __init__(self, trends: list[TrendRecord], gaps: list[GapRecord], opps: list[OpportunityRecord], fws: list[FutureWorkRecord]):
        self.trends = trends
        self.gaps = gaps
        self.opps = opps
        self.fws = fws
        self.errors = []
        
    def validate(self) -> tuple[bool, list[str]]:
        self._check_provenance(self.trends, "Trend")
        self._check_provenance(self.gaps, "Gap")
        self._check_provenance(self.opps, "Opportunity")
        self._check_provenance(self.fws, "FutureWork")
        
        return len(self.errors) == 0, self.errors
        
    def _check_provenance(self, records: list, rtype: str):
        for r in records:
            if not r.ProvenanceList:
                self.errors.append(f"Missing ProvenanceList in {rtype}")
            for prov in r.ProvenanceList:
                if not prov.PDF_ID:
                    self.errors.append(f"Missing PDF_ID in {rtype} provenance")
                if not prov.EvidenceID and not prov.EntityID and not prov.TaxonomyNode and not prov.GraphNode:
                    self.errors.append(f"Empty provenance tracing in {rtype}")
