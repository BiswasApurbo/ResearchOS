from researchos_sdk import BasePlugin, PluginContext

class StatsPlugin(BasePlugin):
    def initialize(self) -> None:
        pass
        
    def validate(self) -> bool:
        return True
        
    def run(self, context: PluginContext) -> None:
        print(f"[{self.manifest.name}] Generating statistics for job {context.job_id}")
        context.add_artifact("stats", {"nodes": 150, "edges": 300}, "json")
        
    def shutdown(self) -> None:
        pass
