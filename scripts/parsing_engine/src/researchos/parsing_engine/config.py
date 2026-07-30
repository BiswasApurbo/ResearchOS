import os
from pathlib import Path

from pydantic_settings import BaseSettings


class ParserConfig(BaseSettings):
    """Global Configuration for the PDF Parsing Engine."""
    
    PARSER_VERSION: int = 1
    MAX_TIMEOUT_SECONDS: int = 300
    
    # Global Repository Paths
    GLOBAL_REPO_DIR: Path = Path(os.path.expanduser("~/.researchos/binary_repo"))
    PARSED_OBJECTS_DIR: Path = Path(os.path.expanduser("~/.researchos/binary_repo/parsed_objects"))
    MANIFEST_PATH: Path = Path(os.path.expanduser("~/.researchos/binary_repo/GlobalParseManifest.csv"))
    
    class Config:
        env_prefix = "RESEARCHOS_PARSER_"

config = ParserConfig()

# Ensure directories exist
config.PARSED_OBJECTS_DIR.mkdir(parents=True, exist_ok=True)
