from abc import ABC, abstractmethod

from .context import GapContext


class GapPipelineStage(ABC):
    @abstractmethod
    def run(self, context: GapContext) -> GapContext:
        pass
