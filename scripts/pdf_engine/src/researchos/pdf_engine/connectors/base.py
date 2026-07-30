from abc import ABC, abstractmethod
from pathlib import Path

import aiohttp


class BasePDFConnector(ABC):
    """Abstract Base Connector for PDF Retrieval Routes."""
    
    @abstractmethod
    def get_source_name(self) -> str:
        pass
        
    @abstractmethod
    async def fetch_pdf(self, paper_record: dict, session: aiohttp.ClientSession, download_dir: Path) -> tuple[bool, Path | None, str]:
        """
        Executes the route.
        Returns: (success_bool, local_path_to_downloaded_pdf, notes_json_string)
        """
