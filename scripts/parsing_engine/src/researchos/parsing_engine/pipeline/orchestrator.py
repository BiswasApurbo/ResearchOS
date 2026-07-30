import time

from .context import ParseContext
from .stage import PipelineStage


class PipelineOrchestrator:
    """Manages execution of an ordered sequence of PipelineStages."""
    
    def __init__(self, stages: list[PipelineStage]):
        self.stages = stages

    def execute(self, context: ParseContext, start_stage: str = None) -> ParseContext:
        """
        Executes the pipeline on the given context.
        Supports resuming from a specific start_stage.
        """
        skip = start_stage is not None
        
        for stage in self.stages:
            if skip:
                if stage.stage_name == start_stage:
                    skip = False
                else:
                    context.add_timing(f"{stage.stage_name}_skipped", 0.0)
                    continue
            
            context.CurrentStage = stage.stage_name
            
            if not stage.validate(context):
                context.add_error(f"Validation failed for stage {stage.stage_name}")
                break
                
            start_time = time.time()
            try:
                context = stage.run(context)
                duration = time.time() - start_time
                context.add_timing(stage.stage_name, duration)
                
                # If a stage added critical errors, stop pipeline
                if len(context.Errors) > 0:
                    break
                    
            except Exception as e:
                context.add_error(f"Stage {stage.stage_name} crashed: {e!s}")
                break
                
        return context
