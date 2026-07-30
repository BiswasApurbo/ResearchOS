from abc import ABC, abstractmethod

from researchos.query_engine.pipeline.context import QueryContext


class QueryPipelineStage(ABC):
    @abstractmethod
    def run(self, context: QueryContext) -> QueryContext:
        pass
