import os
import yaml
import importlib.util
from typing import Dict, Any, Optional
from researchos_sdk import PluginManifest, BasePlugin

class PluginRegistry:
    """Discovers, loads, and maintains the state of ResearchOS extensions."""
    
    def __init__(self, plugins_dir: str = "plugins"):
        self.plugins_dir = plugins_dir
        self.plugins: Dict[str, BasePlugin] = {}
        self.manifests: Dict[str, PluginManifest] = {}
        self.enabled_states: Dict[str, bool] = {}
        
    def discover(self) -> None:
        """Scan the plugins directory for plugin.yaml files."""
        if not os.path.exists(self.plugins_dir):
            return
            
        for item in os.listdir(self.plugins_dir):
            plugin_path = os.path.join(self.plugins_dir, item)
            manifest_path = os.path.join(plugin_path, "plugin.yaml")
            
            if os.path.isdir(plugin_path) and os.path.exists(manifest_path):
                self._load_manifest(manifest_path, plugin_path)
                
    def _load_manifest(self, manifest_path: str, plugin_path: str) -> None:
        with open(manifest_path, 'r') as f:
            data = yaml.safe_load(f)
            
        manifest = PluginManifest(**data)
        self.manifests[manifest.id] = manifest
        # Default to disabled unless explicitly enabled
        if manifest.id not in self.enabled_states:
            self.enabled_states[manifest.id] = False
            
    def enable(self, plugin_id: str) -> bool:
        if plugin_id not in self.manifests:
            return False
            
        if plugin_id not in self.plugins:
            # Need to dynamically load the entrypoint
            manifest = self.manifests[plugin_id]
            plugin_path = os.path.join(self.plugins_dir, os.path.basename(os.path.dirname(manifest.entrypoint))) 
            # Simplified loading logic for demonstration:
            try:
                module_name, class_name = manifest.entrypoint.split(":")
                file_path = os.path.join(self.plugins_dir, os.path.basename(plugin_path), f"{module_name}.py")
                
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    plugin_class = getattr(module, class_name)
                    
                    instance = plugin_class(manifest)
                    instance.initialize()
                    if instance.validate():
                        self.plugins[plugin_id] = instance
                        self.enabled_states[plugin_id] = True
                        return True
            except Exception as e:
                print(f"Failed to load plugin {plugin_id}: {e}")
                return False
                
        self.enabled_states[plugin_id] = True
        return True
        
    def disable(self, plugin_id: str) -> bool:
        if plugin_id in self.plugins:
            self.plugins[plugin_id].shutdown()
            self.enabled_states[plugin_id] = False
            return True
        return False
        
    def list_plugins(self) -> Dict[str, Any]:
        return {
            p_id: {
                "manifest": manifest.model_dump(),
                "enabled": self.enabled_states.get(p_id, False)
            }
            for p_id, manifest in self.manifests.items()
        }
