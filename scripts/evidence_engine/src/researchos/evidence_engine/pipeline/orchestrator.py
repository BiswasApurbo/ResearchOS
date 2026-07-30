
from researchos.evidence_engine.pipeline.context import ExtractionContext
from researchos.evidence_engine.pipeline.interfaces import ExtractionStage


class PipelineOrchestrator:
    def __init__(self, stages: list[ExtractionStage]):
        self.stages = stages

    def execute(self, context: ExtractionContext) -> ExtractionContext:
        for stage in self.stages:
            context = stage.run(context)
            if context.Errors:
                break
        return context
