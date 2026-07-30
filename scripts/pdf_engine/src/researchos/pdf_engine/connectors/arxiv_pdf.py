import asyncio
import json
from pathlib import Path

import aiohttp

from .base import BasePDFConnector


class ArxivPDFConnector(BasePDFConnector):
    def get_source_name(self) -> str:
        return "arXiv"
        
    async def fetch_pdf(self, paper_record: dict, session: aiohttp.ClientSession, download_dir: Path) -> tuple[bool, Path | None, str]:
        arxiv_id = paper_record.get("Provenance_ArxivId")
        if not arxiv_id:
            return False, None, "{}"
            
        # Transform http://arxiv.org/abs/1234.5678 into https://export.arxiv.org/pdf/1234.5678.pdf
        pdf_id = arxiv_id.split("/abs/")[-1]
        pdf_url = f"https://export.arxiv.org/pdf/{pdf_id}.pdf"
        
        target_path = download_dir / f"temp_{paper_record['GlobalID']}_{self.get_source_name()}.pdf"
        
        try:
            async with session.get(pdf_url, timeout=30) as response:
                if response.status == 200:
                    with open(target_path, "wb") as f:
                        async for chunk in response.content.iter_chunked(8192):
                            f.write(chunk)
                            
                    notes = json.dumps({
                        "retrieval_url": pdf_url,
                        "source": self.get_source_name(),
                        "http_status": 200
                    })
                    # Rate limit requirement for arXiv export
                    await asyncio.sleep(3)
                    return True, target_path, notes
        except Exception:
            pass
            
        return False, None, "{}"
