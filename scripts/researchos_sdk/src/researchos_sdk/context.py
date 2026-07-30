from typing import Any, Dict, List

class PluginContext:
    """
    An isolated, read-only payload wrapper representing the current state of a pipeline job.
    Plugins should interact with the platform EXCLUSIVELY through this context object.
    """
    
    def __init__(self, job_id: str, inputs: Dict[str, Any], project_id: str):
        self._job_id = job_id
        self._inputs = inputs
        self._project_id = project_id
        self._artifacts: List[Dict[str, Any]] = []
        
    @property
    def job_id(self) -> str:
        return self._job_id
        
    @property
    def project_id(self) -> str:
        return self._project_id
        
    def get_input(self, key: str) -> Any:
        """Retrieve a specific input from the pipeline."""
        return self._inputs.get(key)
        
    def add_artifact(self, name: str, data: Any, type: str = "json") -> None:
        """Emit an artifact to be saved by the platform."""
        self._artifacts.append({
            "name": name,
            "data": data,
            "type": type
        })
        
    def get_artifacts(self) -> List[Dict[str, Any]]:
        return self._artifacts
