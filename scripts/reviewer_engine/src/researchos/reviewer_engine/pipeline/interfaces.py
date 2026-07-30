from abc import ABC, abstractmethod

from researchos.reviewer_engine.pipeline.context import ReviewerContext


class ReviewerPipelineStage(ABC):
    @abstractmethod
    def run(self, context: ReviewerContext) -> ReviewerContext:
        pass
