from abc import ABC, abstractmethod

from researchos.writing_engine.pipeline.context import WritingContext


class WritingPipelineStage(ABC):
    @abstractmethod
    def run(self, context: WritingContext) -> WritingContext:
        pass
