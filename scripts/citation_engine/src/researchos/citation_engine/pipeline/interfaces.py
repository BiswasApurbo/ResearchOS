from abc import ABC, abstractmethod

from researchos.citation_engine.pipeline.context import CitationContext


class CitationPipelineStage(ABC):
    @abstractmethod
    def run(self, context: CitationContext) -> CitationContext:
        pass
