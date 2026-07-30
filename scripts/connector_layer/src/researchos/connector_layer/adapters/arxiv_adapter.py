import hashlib
import xml.etree.ElementTree as ET

from ..logger import get_logger
from ..models import UnifiedPaperRecord
from .base_adapter import BaseAdapter

logger = get_logger("ArxivAdapter")

class ArxivAdapter(BaseAdapter):
    def parse(self, raw_payloads: list[str], fetch_timestamp: str) -> list[UnifiedPaperRecord]:
        records = []
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        for xml_page in raw_payloads:
            try:
                root = ET.fromstring(xml_page)
                for entry in root.findall('atom:entry', ns):
                    try:
                        records.append(self._normalize(entry, ns, fetch_timestamp))
                    except Exception as e:
                        logger.warning(f"Failed to normalize arXiv entry: {e}")
            except ET.ParseError as e:
                logger.warning(f"Failed to parse arXiv XML page: {e}")
                
        return records
        
    def _normalize(self, entry: ET.Element, ns: dict, fetch_timestamp: str) -> UnifiedPaperRecord:
        arxiv_id = entry.findtext('atom:id', '', ns)
        title = entry.findtext('atom:title', '', ns).replace('\n', ' ').strip()
        abstract = entry.findtext('atom:summary', '', ns).replace('\n', ' ').strip()
        
        published = entry.findtext('atom:published', '', ns)
        year = published[:4] if published else ""
        
        authors = []
        for author in entry.findall('atom:author', ns):
            name = author.findtext('atom:name', '', ns)
            if name: authors.append(name)
        authors_str = "; ".join(authors)
        
        gid = f"PPR-{hashlib.sha1(f'{title.lower()}{year}'.encode()).hexdigest()}"
        
        payload_hash = hashlib.md5(ET.tostring(entry, encoding='utf8')).hexdigest()
        
        return UnifiedPaperRecord(
            GlobalID=gid,
            Title=title,
            Authors=authors_str,
            Year=year,
            DatabaseSource="arXiv",
            URL=arxiv_id,
            Abstract=abstract,
            # Provenance
            Provenance_ArxivId=arxiv_id,
            Provenance_Connector="ArxivConnector",
            Provenance_Timestamp=fetch_timestamp,
            Provenance_PayloadHash=payload_hash
        )
