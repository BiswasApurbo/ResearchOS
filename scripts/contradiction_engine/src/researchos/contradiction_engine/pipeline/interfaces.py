from abc import ABC, abstractmethod

from .context import ContradictionContext


class ContradictionPipelineStage(ABC):
    @abstractmethod
    def run(self, context: ContradictionContext) -> ContradictionContext:
        pass
