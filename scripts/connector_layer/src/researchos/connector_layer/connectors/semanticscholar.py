import asyncio
from typing import Any

import aiohttp

from ..config import settings
from ..exceptions import APIUnavailableError
from ..logger import get_logger
from ..models import SearchContext
from .base import BaseConnector

logger = get_logger("SemanticScholarConnector")

class SemanticScholarConnector(BaseConnector):
    BASE_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
    
    def get_source_name(self) -> str:
        return "SemanticScholar"
        
    async def fetch(self, context: SearchContext, session: aiohttp.ClientSession) -> tuple[str, list[dict[str, Any]]]:
        logger.info(f"Starting Semantic Scholar fetch for query: '{context.query}'")
        
        headers = {"User-Agent": settings.user_agent}
        if settings.semantic_scholar_api_key:
            headers["x-api-key"] = settings.semantic_scholar_api_key
            
        params = {
            "query": context.query,
            "limit": "100",
            "offset": "0",
            "fields": "title,authors,year,venue,citationCount,abstract,externalIds,url"
        }
        
        if context.year_start:
            params["year"] = f"{context.year_start}-"
            
        raw_records: list[dict[str, Any]] = []
        offset = 0
        
        while len(raw_records) < context.max_results_per_source:
            params["offset"] = str(offset)
            data = await self._fetch_page_with_retry(session, self.BASE_URL, params, headers)
            
            items = data.get("data", [])
            if not items:
                break
                
            raw_records.extend(items)
            
            if "next" not in data or data["next"] >= data.get("total", 0):
                break
                
            offset = data["next"]
            await asyncio.sleep(1.0 / settings.semantic_scholar_rps)
            
            if len(raw_records) >= context.max_results_per_source:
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
        raise APIUnavailableError(f"Semantic Scholar failed after {retries} retries.")
