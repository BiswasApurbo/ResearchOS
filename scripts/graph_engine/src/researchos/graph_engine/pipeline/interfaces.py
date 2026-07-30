from abc import ABC, abstractmethod

from researchos.graph_engine.pipeline.context import GraphContext


class GraphPipelineStage(ABC):
    @abstractmethod
    def run(self, context: GraphContext) -> GraphContext:
        pass
