from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_TITLE: str = "ResearchOS API Gateway"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "Production-grade REST API for ResearchOS Pipeline orchestration."
    DEBUG: bool = False
    
    # Define arbitrary max limits for API limits if needed
    MAX_CONCURRENT_JOBS: int = 5
    
    class Config:
        env_file = ".env"

settings = Settings()
