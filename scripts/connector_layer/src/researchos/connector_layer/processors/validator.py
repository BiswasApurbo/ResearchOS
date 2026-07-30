
from ..logger import get_logger
from ..models import UnifiedPaperRecord

logger = get_logger("Validator")

class Validator:
    """Strictly validates records. Malformed records are dropped."""
    
    def validate(self, records: list[UnifiedPaperRecord]) -> tuple[list[UnifiedPaperRecord], list[dict]]:
        logger.info(f"Validating {len(records)} records...")
        valid = []
        failed = []
        
        for r in records:
            errors = []
            if not r.GlobalID.startswith("PPR-"):
                errors.append("Invalid GlobalID Prefix")
            if not r.Title:
                errors.append("Missing Title")
            if r.Year:
                try:
                    y = int(r.Year)
                    if not (1900 <= y <= 2100):
                        errors.append("Year out of bounds")
                except ValueError:
                    errors.append("Year is not an integer")
                    
            if errors:
                failed.append({"id": r.GlobalID, "title": r.Title, "errors": errors})
            else:
                valid.append(r)
                
        if failed:
            logger.warning(f"Validation dropped {len(failed)} malformed records.")
        return valid, failed
