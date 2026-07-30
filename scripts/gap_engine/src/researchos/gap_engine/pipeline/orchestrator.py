
from .context import GapContext
from .interfaces import GapPipelineStage


class GapOrchestrator:
    def __init__(self, stages: list[GapPipelineStage]):
        self.stages = stages
        
    def execute(self, context: GapContext) -> GapContext:
        for stage in self.stages:
            context = stage.run(context)
        return context
