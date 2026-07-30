
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    user_agent: str = "ResearchOS-Connector/1.0 (mailto:admin@researchos.local)"
    global_timeout_seconds: int = 30
    
    # Rate Limits (Requests per second)
    openalex_rps: int = 10
    semantic_scholar_rps: int = 1
    crossref_rps: int = 20
    arxiv_rps: float = 0.33  # 1 req per 3 seconds
    
    # Optional API Keys for future use
    semantic_scholar_api_key: str | None = None
    
    class Config:
        env_file = ".env"
        env_prefix = "ROS_"

settings = Settings()
