import hashlib
import json
from typing import Any

from ..logger import get_logger
from ..models import UnifiedPaperRecord
from .base_adapter import BaseAdapter

logger = get_logger("SemanticScholarAdapter")

class SemanticScholarAdapter(BaseAdapter):
    def parse(self, raw_payloads: list[dict[str, Any]], fetch_timestamp: str) -> list[UnifiedPaperRecord]:
        records = []
        for work in raw_payloads:
            try:
                records.append(self._normalize(work, fetch_timestamp))
            except Exception as e:
                logger.warning(f"Failed to normalize SemanticScholar record: {e}")
        return records
        
    def _normalize(self, work: dict[str, Any], fetch_timestamp: str) -> UnifiedPaperRecord:
        ext_ids = work.get("externalIds") or {}
        doi = ext_ids.get("DOI", "")
        
        title = work.get("title") or ""
        year = str(work.get("year") or "")
        
        gid = f"PPR-{hashlib.sha1((doi or f'{title.lower()}{year}').encode('utf-8')).hexdigest()}"
        
        authors = [a.get("name", "") for a in work.get("authors", [])]
        authors_str = "; ".join(filter(None, authors))
        
        s2_id = work.get("paperId", "")
        payload_hash = hashlib.md5(json.dumps(work, sort_keys=True).encode('utf-8')).hexdigest()
        
        return UnifiedPaperRecord(
            GlobalID=gid,
            DOI=doi,
            Title=title,
            Authors=authors_str,
            Year=year,
            Venue=work.get("venue", ""),
            DatabaseSource="SemanticScholar",
            URL=work.get("url", ""),
            CitationCount=work.get("citationCount", 0),
            Abstract=work.get("abstract", ""),
            source_payload=work,
            Provenance_S2Id=s2_id,
            Provenance_Connector="SemanticScholarConnector",
            Provenance_Timestamp=fetch_timestamp,
            Provenance_PayloadHash=payload_hash
        )
