import json
from pathlib import Path

import aiohttp

from .base import BasePDFConnector


class OpenAlexOAConnector(BasePDFConnector):
    def get_source_name(self) -> str:
        return "OpenAlexOA"
        
    async def fetch_pdf(self, paper_record: dict, session: aiohttp.ClientSession, download_dir: Path) -> tuple[bool, Path | None, str]:
        # Rely on the original payload we preserved if we needed to.
        # However, OpenAlex payload isn't directly in the CSV.
        # But we can query OpenAlex via DOI or OpenAlexId to get the OA URL.
        openalex_id = paper_record.get("Provenance_OpenAlexId")
        doi = paper_record.get("DOI")
        
        target_id = openalex_id if openalex_id else doi
        if not target_id:
            return False, None, "{}"
            
        api_url = f"https://api.openalex.org/works/{target_id}"
        
        try:
            async with session.get(api_url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    oa_url = data.get("open_access", {}).get("oa_url")
                    
                    if oa_url and oa_url.endswith(".pdf"):
                        target_path = download_dir / f"temp_{paper_record['GlobalID']}_{self.get_source_name()}.pdf"
                        
                        async with session.get(oa_url, timeout=30) as pdf_resp:
                            if pdf_resp.status == 200:
                                with open(target_path, "wb") as f:
                                    async for chunk in pdf_resp.content.iter_chunked(8192):
                                        f.write(chunk)
                                        
                                notes = json.dumps({
                                    "retrieval_url": oa_url,
                                    "source": self.get_source_name(),
                                    "http_status": 200
                                })
                                return True, target_path, notes
        except Exception:
            pass
            
        return False, None, "{}"
