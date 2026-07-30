import time
import traceback

from researchos.entity_engine.pipeline.context import ResolutionContext
from researchos.entity_engine.pipeline.interfaces import PipelineStage


class PipelineOrchestrator:
    def __init__(self, stages: list[PipelineStage]):
        self.stages = stages

    def execute(self, context: ResolutionContext) -> ResolutionContext:
        start_time = time.time()
        for stage in self.stages:
            try:
                context = stage.run(context)
                if context.Errors:
                    break
            except Exception as e:
                error_msg = f"Stage {stage.__class__.__name__} crashed: {e!s}\n{traceback.format_exc()}"
                context.Errors.append(error_msg)
                break
                
        context.Metrics["processing_time_seconds"] = time.time() - start_time
        return context
