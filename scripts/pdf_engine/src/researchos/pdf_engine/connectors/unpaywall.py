import json
from pathlib import Path

import aiohttp

from .base import BasePDFConnector


class UnpaywallConnector(BasePDFConnector):
    def get_source_name(self) -> str:
        return "Unpaywall"
        
    async def fetch_pdf(self, paper_record: dict, session: aiohttp.ClientSession, download_dir: Path) -> tuple[bool, Path | None, str]:
        doi = paper_record.get("DOI")
        if not doi:
            return False, None, "{}"
            
        api_url = f"https://api.unpaywall.org/v2/{doi}?email=researchos@example.com"
        
        try:
            async with session.get(api_url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    best_oa = data.get("best_oa_location")
                    if best_oa and best_oa.get("url_for_pdf"):
                        pdf_url = best_oa.get("url_for_pdf")
                        
                        target_path = download_dir / f"temp_{paper_record['GlobalID']}_{self.get_source_name()}.pdf"
                        
                        # Fetch the actual PDF
                        async with session.get(pdf_url, timeout=30) as pdf_resp:
                            if pdf_resp.status == 200:
                                with open(target_path, "wb") as f:
                                    async for chunk in pdf_resp.content.iter_chunked(8192):
                                        f.write(chunk)
                                        
                                notes = json.dumps({
                                    "retrieval_url": pdf_url,
                                    "source": self.get_source_name(),
                                    "http_status": 200
                                })
                                return True, target_path, notes
        except Exception:
            pass
            
        return False, None, "{}"
