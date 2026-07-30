import asyncio
from typing import Any

import aiohttp

from ..config import settings
from ..exceptions import APIUnavailableError
from ..logger import get_logger
from ..models import SearchContext
from .base import BaseConnector

logger = get_logger("CrossrefConnector")

class CrossrefConnector(BaseConnector):
    BASE_URL = "https://api.crossref.org/works"
    
    def get_source_name(self) -> str:
        return "Crossref"
        
    async def fetch(self, context: SearchContext, session: aiohttp.ClientSession) -> tuple[str, list[dict[str, Any]]]:
        logger.info(f"Starting Crossref fetch for query: '{context.query}'")
        
        headers = {"User-Agent": settings.user_agent}
        params = {
            "query": context.query,
            "rows": "100",
            "cursor": "*"
        }
        
        raw_records: list[dict[str, Any]] = []
        
        while len(raw_records) < context.max_results_per_source:
            data = await self._fetch_page_with_retry(session, self.BASE_URL, params, headers)
            
            message = data.get("message", {})
            items = message.get("items", [])
            
            if not items:
                logger.info("No more results from Crossref.")
                break
                
            raw_records.extend(items)
            
            cursor = message.get("next-cursor")
            if not cursor:
                break
                
            params["cursor"] = cursor
            
            await asyncio.sleep(1.0 / settings.crossref_rps)
            
            if len(raw_records) >= context.max_results_per_source:
                logger.info(f"Reached max results limit ({context.max_results_per_source}) for Crossref.")
                break
                
        return self.get_source_name(), raw_records[:context.max_results_per_source]
        
    async def _fetch_page_with_retry(self, session: aiohttp.ClientSession, url: str, params: dict, headers: dict, retries: int = 3) -> dict:
        for attempt in range(retries):
            try:
                async with session.get(url, params=params, headers=headers, timeout=settings.global_timeout_seconds) as response:
                    if response.status == 200:
                        return await response.json()
                    elif response.status in [429, 502, 503, 504]:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    else:
                        response.raise_for_status()
            except Exception:
                await asyncio.sleep(2 ** attempt)
        raise APIUnavailableError(f"Crossref failed after {retries} retries.")
