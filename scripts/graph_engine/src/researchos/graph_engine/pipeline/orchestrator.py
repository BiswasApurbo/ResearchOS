
from researchos.graph_engine.pipeline.context import GraphContext
from researchos.graph_engine.pipeline.interfaces import GraphPipelineStage


class GraphOrchestrator:
    def __init__(self, stages: list[GraphPipelineStage]):
        self.stages = stages
        
    def execute(self, context: GraphContext) -> GraphContext:
        for stage in self.stages:
            context = stage.run(context)
        return context
