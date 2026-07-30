import asyncio

import aiohttp

from ..config import settings
from ..exceptions import APIUnavailableError
from ..logger import get_logger
from ..models import SearchContext
from .base import BaseConnector

logger = get_logger("ArxivConnector")

class ArxivConnector(BaseConnector):
    BASE_URL = "http://export.arxiv.org/api/query"
    
    def get_source_name(self) -> str:
        return "arXiv"
        
    async def fetch(self, context: SearchContext, session: aiohttp.ClientSession) -> tuple[str, list[str]]:
        logger.info(f"Starting arXiv fetch for query: '{context.query}'")
        
        # arXiv expects search_query like "all:electron"
        query_str = f"all:{context.query.replace(' ', '+')}"
        
        params = {
            "search_query": query_str,
            "max_results": 100,
            "start": 0
        }
        
        raw_xml_pages: list[str] = []
        start = 0
        
        while len(raw_records := raw_xml_pages) * 100 < context.max_results_per_source:
            params["start"] = start
            
            xml_data = await self._fetch_page_with_retry(session, self.BASE_URL, params)
            
            # Simple heuristic to detect if no more entries are present
            if "<entry>" not in xml_data:
                break
                
            raw_xml_pages.append(xml_data)
            start += 100
            
            # arXiv requires exactly 3 seconds between requests
            await asyncio.sleep(settings.arxiv_rps)
            
        return self.get_source_name(), raw_xml_pages
        
    async def _fetch_page_with_retry(self, session: aiohttp.ClientSession, url: str, params: dict, retries: int = 3) -> str:
        for attempt in range(retries):
            try:
                async with session.get(url, params=params, timeout=settings.global_timeout_seconds) as response:
                    if response.status == 200:
                        return await response.text()
                    elif response.status in [429, 502, 503, 504]:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    else:
                        response.raise_for_status()
            except Exception:
                await asyncio.sleep(2 ** attempt)
        raise APIUnavailableError(f"arXiv failed after {retries} retries.")
