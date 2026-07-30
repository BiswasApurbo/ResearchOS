from abc import ABC, abstractmethod
from typing import Any
from .context import PluginContext
from .models import PluginManifest

class BasePlugin(ABC):
    """Abstract base class that all ResearchOS plugins must inherit from."""
    
    def __init__(self, manifest: PluginManifest):
        self.manifest = manifest
        self.logger = None  # Will be injected by the PluginManager

    @abstractmethod
    def initialize(self) -> None:
        """Called when the plugin is loaded into memory."""
        pass

    @abstractmethod
    def validate(self) -> bool:
        """Called to ensure the plugin environment and dependencies are healthy."""
        pass

    @abstractmethod
    def run(self, context: PluginContext) -> Any:
        """The main execution payload of the plugin."""
        pass

    @abstractmethod
    def shutdown(self) -> None:
        """Called during graceful termination or disablement."""
        pass
