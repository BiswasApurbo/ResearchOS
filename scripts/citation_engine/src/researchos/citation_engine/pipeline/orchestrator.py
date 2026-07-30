import time

from researchos.citation_engine.pipeline.context import CitationContext
from researchos.citation_engine.pipeline.interfaces import CitationPipelineStage


class CitationOrchestrator:
    def __init__(self, stages: list[CitationPipelineStage]):
        self.stages = stages

    def execute(self, context: CitationContext) -> CitationContext:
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
