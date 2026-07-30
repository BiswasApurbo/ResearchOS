import time

from researchos.writing_engine.pipeline.context import WritingContext
from researchos.writing_engine.pipeline.interfaces import WritingPipelineStage


class WritingOrchestrator:
    def __init__(self, stages: list[WritingPipelineStage]):
        self.stages = stages

    def execute(self, context: WritingContext) -> WritingContext:
        try:
            for i, stage in enumerate(self.stages):
                stage_name = stage.__class__.__name__
                start_time = time.time()
                
                context = stage.run(context)
                
                runtime = time.time() - start_time
                context.Metrics[f"{stage_name}_runtime"] = runtime
                
                if context.Errors:
                    break
        except Exception as e:
            context.Errors.append(f"Pipeline crashed during {stage_name}: {e!s}")
            
        return context
