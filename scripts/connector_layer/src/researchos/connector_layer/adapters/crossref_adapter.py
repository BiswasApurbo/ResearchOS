import hashlib
import json
from typing import Any

from ..logger import get_logger
from ..models import UnifiedPaperRecord
from .base_adapter import BaseAdapter

logger = get_logger("CrossrefAdapter")

class CrossrefAdapter(BaseAdapter):
    def parse(self, raw_payloads: list[dict[str, Any]], fetch_timestamp: str) -> list[UnifiedPaperRecord]:
        records = []
        for work in raw_payloads:
            try:
                records.append(self._normalize(work, fetch_timestamp))
            except Exception as e:
                logger.warning(f"Failed to normalize Crossref record: {e}")
        return records
        
    def _normalize(self, work: dict[str, Any], fetch_timestamp: str) -> UnifiedPaperRecord:
        doi = work.get("DOI", "")
        title_list = work.get("title", [])
        title = title_list[0] if title_list else ""
        
        # Extract year
        year = ""
        issued = work.get("issued", {}).get("date-parts", [[]])
        if issued and issued[0]:
            year = str(issued[0][0])
            
        gid = f"PPR-{hashlib.sha1((doi or f'{title.lower()}{year}').encode('utf-8')).hexdigest()}"
        
        # Extract authors
        authors = []
        for a in work.get("author", []):
            name = f"{a.get('given', '')} {a.get('family', '')}".strip()
            if name: authors.append(name)
        authors_str = "; ".join(authors)
        
        container = work.get("container-title", [])
        venue = container[0] if container else ""
        publisher = work.get("publisher", "")
        
        payload_hash = hashlib.md5(json.dumps(work, sort_keys=True).encode('utf-8')).hexdigest()
        
        return UnifiedPaperRecord(
            GlobalID=gid,
            DOI=doi,
            Title=title,
            Authors=authors_str,
            Year=year,
            Venue=venue,
            Publisher=publisher,
            DatabaseSource="Crossref",
            URL=work.get("URL", ""),
            CitationCount=work.get("is-referenced-by-count", 0),
            Abstract=work.get("abstract", ""),
            source_payload=work,
            Provenance_Connector="CrossrefConnector",
            Provenance_Timestamp=fetch_timestamp,
            Provenance_PayloadHash=payload_hash
        )
