from abc import ABC, abstractmethod

from .context import ParseContext


class PipelineStage(ABC):
    """Abstract interface for all parsing pipeline stages."""
    
    @property
    @abstractmethod
    def stage_name(self) -> str:
        pass
        
    @property
    @abstractmethod
    def version(self) -> int:
        pass
        
    @property
    @abstractmethod
    def supported_inputs(self) -> list[str]:
        pass
        
    @property
    @abstractmethod
    def produced_outputs(self) -> list[str]:
        pass

    @abstractmethod
    def validate(self, context: ParseContext) -> bool:
        """Validates if the context has the prerequisites to run this stage."""

    @abstractmethod
    def run(self, context: ParseContext) -> ParseContext:
        """Executes the stage logic and returns the updated context."""
