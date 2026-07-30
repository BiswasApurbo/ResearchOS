
from .context import TaxonomyContext
from .interfaces import TaxonomyPipelineStage


class TaxonomyOrchestrator:
    def __init__(self, stages: list[TaxonomyPipelineStage]):
        self.stages = stages
        
    def execute(self, context: TaxonomyContext) -> TaxonomyContext:
        for stage in self.stages:
            context = stage.run(context)
        return context
