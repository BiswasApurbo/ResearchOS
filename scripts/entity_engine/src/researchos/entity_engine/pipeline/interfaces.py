from abc import ABC, abstractmethod

from researchos.entity_engine.pipeline.context import ResolutionContext


class PipelineStage(ABC):
    @abstractmethod
    def run(self, context: ResolutionContext) -> ResolutionContext:
        """Execute stage logic and return the updated context."""
