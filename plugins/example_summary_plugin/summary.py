from researchos_sdk import BasePlugin, PluginContext

class SummaryPlugin(BasePlugin):
    def initialize(self) -> None:
        pass
        
    def validate(self) -> bool:
        return True
        
    def run(self, context: PluginContext) -> None:
        print(f"[{self.manifest.name}] Generating summary for job {context.job_id}")
        context.add_artifact("summary", {"tl_dr": "This is a mocked summary"}, "json")
        
    def shutdown(self) -> None:
        pass
