import time

from researchos.query_engine.pipeline.context import QueryContext
from researchos.query_engine.pipeline.interfaces import QueryPipelineStage


class QueryOrchestrator:
    def __init__(self, stages: list[QueryPipelineStage]):
        self.stages = stages

    def execute(self, context: QueryContext) -> QueryContext:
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
