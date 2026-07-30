from abc import ABC, abstractmethod

from researchos.synthesis_engine.pipeline.context import SynthesisContext


class SynthesisPipelineStage(ABC):
    @abstractmethod
    def run(self, context: SynthesisContext) -> SynthesisContext:
        pass
