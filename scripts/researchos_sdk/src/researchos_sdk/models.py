from pydantic import BaseModel, Field
from typing import List, Optional

class PluginManifest(BaseModel):
    """Schema representing a plugin.yaml manifest file."""
    id: str = Field(..., description="Unique identifier for the plugin (e.g., com.example.summary)")
    name: str = Field(..., description="Human-readable name")
    version: str = Field(..., description="Semantic version string")
    author: str = Field(..., description="Author or organization name")
    license: str = Field("MIT", description="License string")
    description: str = Field(..., description="Short description of capabilities")
    entrypoint: str = Field(..., description="Module path to the plugin class (e.g., main:MyPlugin)")
    dependencies: List[str] = Field(default_factory=list, description="List of pip dependencies")
    researchos_version: str = Field(">=0.1.0", description="Compatible ResearchOS version requirement")
    
    # Optional metadata
    tags: List[str] = Field(default_factory=list)
