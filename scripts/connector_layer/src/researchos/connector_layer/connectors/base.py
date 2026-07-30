from abc import ABC, abstractmethod
from typing import Any

import aiohttp

from ..models import SearchContext


class BaseConnector(ABC):
    """Abstract Base Connector enforcing the standardized execution pattern."""
    
    @abstractmethod
    async def fetch(self, context: SearchContext, session: aiohttp.ClientSession) -> tuple[str, list[Any]]:
        """
        Executes the API query, manages pagination, handles rate limits,
        and returns a tuple of (Source Name, List of Raw Payloads).
        """
        
    @abstractmethod
    def get_source_name(self) -> str:
        """Returns the unique identifier of the API source."""
