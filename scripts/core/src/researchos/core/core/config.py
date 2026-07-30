
from pydantic_settings import BaseSettings, SettingsConfigDict


class ResearchOSConfig(BaseSettings):
    BASE_STORAGE_PATH: str = "production_storage"
    
    # Engine specific inputs
    PDF_INPUT_DIR: str = "production_storage/pdfs"
    PARSING_OUTPUT_DIR: str = "production_storage/parsing"
    EVIDENCE_OUTPUT_DIR: str = "production_storage/evidence"
    ENTITY_OUTPUT_DIR: str = "production_storage/entity"
    GRAPH_OUTPUT_DIR: str = "production_storage/graph"
    TAXONOMY_OUTPUT_DIR: str = "production_storage/taxonomy"
    CONTRADICTION_OUTPUT_DIR: str = "production_storage/contradiction"
    GAP_OUTPUT_DIR: str = "production_storage/gap"
    
    model_config = SettingsConfigDict(env_prefix="ROS_")

config = ResearchOSConfig()
