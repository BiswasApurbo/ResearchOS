
from researchos.contradiction_engine.contradiction.models import (
    AgreementRecord,
    ConflictRecord,
)


class ContradictionValidator:
    def __init__(self, contradictions: list[ConflictRecord], agreements: list[AgreementRecord]):
        self.contradictions = contradictions
        self.agreements = agreements
        self.errors = []
        
    def validate(self) -> tuple[bool, list[str]]:
        self._check_provenance(self.contradictions, "Contradiction")
        self._check_provenance(self.agreements, "Agreement")
        self._check_self_conflicts()
        
        return len(self.errors) == 0, self.errors
        
    def _check_provenance(self, records: list, rtype: str):
        for r in records:
            if not r.LeftProvenance.EvidenceID or not r.RightProvenance.EvidenceID:
                self.errors.append(f"Missing EvidenceID in {rtype} {getattr(r, rtype + 'ID', '')}")
            if not r.LeftProvenance.PDF_ID or not r.RightProvenance.PDF_ID:
                self.errors.append(f"Missing PDF_ID in {rtype} {getattr(r, rtype + 'ID', '')}")
                
    def _check_self_conflicts(self):
        for c in self.contradictions:
            if c.LeftProvenance.PDF_ID == c.RightProvenance.PDF_ID:
                self.errors.append(f"Self-conflict detected in PDF {c.LeftProvenance.PDF_ID} for Entity {c.CanonicalEntityID}")
