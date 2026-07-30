import asyncio
from typing import Any

import aiohttp

from ..config import settings
from ..exceptions import (
    APIUnavailableError,
    MalformedResponseError,
)
from ..logger import get_logger
from ..models import SearchContext
from .base import BaseConnector

logger = get_logger("OpenAlexConnector")

class OpenAlexConnector(BaseConnector):
    BASE_URL = "https://api.openalex.org/works"
    
    def get_source_name(self) -> str:
        return "OpenAlex"
        
    async def fetch(self, context: SearchContext, session: aiohttp.ClientSession) -> tuple[str, list[dict[str, Any]]]:
        logger.info(f"Starting OpenAlex fetch for query: '{context.query}'")
        
        headers = {"User-Agent": settings.user_agent}
        params = {
            "search": context.query,
            "per-page": "200",
            "cursor": "*"
        }
        
        if context.year_start:
            params["filter"] = f"from_publication_date:{context.year_start}-01-01"
            
        raw_records: list[dict[str, Any]] = []
        
        while len(raw_records) < context.max_results_per_source:
            data = await self._fetch_page_with_retry(session, self.BASE_URL, params, headers)
            
            if not data or "results" not in data or not data["results"]:
                logger.info("No more results from OpenAlex.")
                break
                
            raw_records.extend(data["results"])
                    
            cursor = data.get("meta", {}).get("next_cursor")
            if not cursor:
                break
                
            params["cursor"] = cursor
            
            await asyncio.sleep(1.0 / settings.openalex_rps)
            
            if len(raw_records) >= context.max_results_per_source:
                logger.info(f"Reached max results limit ({context.max_results_per_source}) for OpenAlex.")
                break
                
        return self.get_source_name(), raw_records[:context.max_results_per_source]
        
    async def _fetch_page_with_retry(self, session: aiohttp.ClientSession, url: str, params: dict, headers: dict, retries: int = 3) -> dict:
        for attempt in range(retries):
            try:
                async with session.get(url, params=params, headers=headers, timeout=settings.global_timeout_seconds) as response:
                    if response.status == 200:
                        try:
                            return await response.json()
                        except Exception as e:
                            raise MalformedResponseError(f"Failed to parse OpenAlex JSON: {e}")
                    elif response.status == 429:
                        logger.warning(f"Rate limited by OpenAlex. Retrying in {2 ** attempt} seconds...")
                        await asyncio.sleep(2 ** attempt)
                        continue
                    elif response.status in [502, 503, 504]:
                        logger.warning(f"OpenAlex unavailable ({response.status}). Retrying in {2 ** attempt} seconds...")
                        await asyncio.sleep(2 ** attempt)
                        continue
                    else:
                        response.raise_for_status()
            except asyncio.TimeoutError:
                logger.warning(f"Timeout connecting to OpenAlex. Retrying in {2 ** attempt} seconds...")
                await asyncio.sleep(2 ** attempt)
            except aiohttp.ClientError as e:
                logger.warning(f"Network error: {e}. Retrying in {2 ** attempt} seconds...")
                await asyncio.sleep(2 ** attempt)
                
        raise APIUnavailableError(f"OpenAlex failed after {retries} retries.")
