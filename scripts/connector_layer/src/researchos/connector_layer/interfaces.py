from abc import ABC, abstractmethod
from typing import Any

import aiohttp

from .models import SearchContext


class IBaseConnector(ABC):
    @abstractmethod
    async def fetch(self, context: SearchContext, session: aiohttp.ClientSession) -> list[dict[str, Any]]:
        """
        Executes the API query, manages pagination autonomously, 
        and returns the raw un-normalized JSON dictionaries.
        """
        
    @abstractmethod
    def get_source_name(self) -> str:
        """Returns the identifier of the source (e.g., 'OpenAlex')."""
