
from .context import ContradictionContext
from .interfaces import ContradictionPipelineStage


class ContradictionOrchestrator:
    def __init__(self, stages: list[ContradictionPipelineStage]):
        self.stages = stages
        
    def execute(self, context: ContradictionContext) -> ContradictionContext:
        for stage in self.stages:
            context = stage.run(context)
        return context
