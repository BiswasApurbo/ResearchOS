from abc import ABC, abstractmethod

from researchos.evidence_engine.pipeline.context import ExtractionContext


class ExtractionStage(ABC):
    @property
    @abstractmethod
    def stage_name(self) -> str:
        pass
        
    @abstractmethod
    def run(self, context: ExtractionContext) -> ExtractionContext:
        pass
