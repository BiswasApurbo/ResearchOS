
from ..logger import get_logger
from ..models import UnifiedPaperRecord

logger = get_logger("Normalizer")

class Normalizer:
    """
    Acts as the final schema sanitizer before deduplication.
    Ensures all fields are rigorously cast and stripped of bad characters.
    """
    def sanitize(self, records: list[UnifiedPaperRecord]) -> list[UnifiedPaperRecord]:
        logger.info(f"Normalizing {len(records)} records...")
        clean_records = []
        for r in records:
            # Strip problematic characters
            r.Title = r.Title.replace("\n", " ").strip() if r.Title else ""
            r.Abstract = r.Abstract.replace("\n", " ").strip() if r.Abstract else ""
            r.Authors = r.Authors.strip() if r.Authors else ""
            
            # Ensure DOI is uniformly formatted
            if r.DOI and r.DOI.startswith("https://doi.org/"):
                r.DOI = r.DOI.replace("https://doi.org/", "")
                
            clean_records.append(r)
        return clean_records
