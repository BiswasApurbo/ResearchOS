from abc import ABC, abstractmethod

from .context import TaxonomyContext


class TaxonomyPipelineStage(ABC):
    @abstractmethod
    def run(self, context: TaxonomyContext) -> TaxonomyContext:
        pass
