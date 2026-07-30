import hashlib
import json
from typing import Any

from ..logger import get_logger
from ..models import UnifiedPaperRecord
from .base_adapter import BaseAdapter

logger = get_logger("OpenAlexAdapter")

class OpenAlexAdapter(BaseAdapter):
    def parse(self, raw_payloads: list[dict[str, Any]], fetch_timestamp: str) -> list[UnifiedPaperRecord]:
        records = []
        for work in raw_payloads:
            try:
                record = self._normalize(work, fetch_timestamp)
                records.append(record)
            except Exception as e:
                logger.warning(f"Failed to normalize OpenAlex record: {e}")
        return records
        
    def _normalize(self, work: dict[str, Any], fetch_timestamp: str) -> UnifiedPaperRecord:
        doi = work.get("doi") or ""
        # Remove https://doi.org/ prefix if present
        if doi.startswith("https://doi.org/"):
            doi = doi.replace("https://doi.org/", "")
            
        title = work.get("title") or ""
        year = str(work.get("publication_year") or "")
        
        if doi:
            hash_str = doi
        else:
            hash_str = f"{title.lower()}{year}"
        
        gid = f"PPR-{hashlib.sha1(hash_str.encode('utf-8')).hexdigest()}"
        
        authorships = work.get("authorships", [])
        author_names = [a.get("author", {}).get("display_name", "") for a in authorships if a.get("author")]
        authors_str = "; ".join(filter(None, author_names))
        
        venue = ""
        publisher = ""
        primary_loc = work.get("primary_location")
        if primary_loc and primary_loc.get("source"):
            venue = primary_loc["source"].get("display_name", "")
            publisher = primary_loc["source"].get("host_organization_name", "")
            
        concepts = work.get("concepts", [])
        domain_names = [c.get("display_name", "") for c in concepts[:3]]
        domain_str = ", ".join(filter(None, domain_names))
        
        abstract = ""
        inv_idx = work.get("abstract_inverted_index")
        if inv_idx:
            word_list = []
            for word, positions in inv_idx.items():
                for pos in positions:
                    word_list.append((pos, word))
            word_list.sort(key=lambda x: x[0])
            abstract = " ".join(w[1] for w in word_list)
            
        openalex_id = work.get("id", "")
        payload_hash = hashlib.md5(json.dumps(work, sort_keys=True).encode('utf-8')).hexdigest()
            
        return UnifiedPaperRecord(
            GlobalID=gid,
            DOI=doi,
            Title=title,
            Authors=authors_str,
            Year=year,
            Venue=venue,
            Publisher=publisher,
            DatabaseSource="OpenAlex",
            URL=openalex_id,
            CitationCount=work.get("cited_by_count", 0),
            Abstract=abstract,
            ResearchDomain=domain_str,
            source_payload=work,
            # Provenance
            Provenance_OpenAlexId=openalex_id,
            Provenance_Connector="OpenAlexConnector",
            Provenance_Timestamp=fetch_timestamp,
            Provenance_PayloadHash=payload_hash
        )
