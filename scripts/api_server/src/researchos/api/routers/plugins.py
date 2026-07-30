from fastapi import APIRouter, HTTPException, Depends
from researchos.api.dependencies import get_current_user, require_project_member, require_project_admin
from researchos.api.database.models import User
from typing import Dict, Any

router = APIRouter(prefix="/projects/{project_id}/plugins", tags=["plugins"])

# Stub registry for API tests
MOCK_PLUGINS = {
    "com.example.summary": {
        "manifest": {"id": "com.example.summary", "name": "Summary Generator", "version": "1.0.0", "author": "ResearchOS"},
        "enabled": True
    }
}

@router.get("")
async def list_plugins(
    project_id: int,
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member)
) -> Dict[str, Any]:
    return MOCK_PLUGINS

@router.get("/{plugin_id}")
async def get_plugin(
    project_id: int,
    plugin_id: str,
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member)
):
    if plugin_id not in MOCK_PLUGINS:
        raise HTTPException(status_code=404, detail="Plugin not found")
    return MOCK_PLUGINS[plugin_id]

@router.post("/{plugin_id}/enable")
async def enable_plugin(
    project_id: int,
    plugin_id: str, 
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_admin)
):
    if plugin_id not in MOCK_PLUGINS:
        raise HTTPException(status_code=404, detail="Plugin not found")
    MOCK_PLUGINS[plugin_id]["enabled"] = True
    return {"status": "enabled"}

@router.post("/{plugin_id}/disable")
async def disable_plugin(
    project_id: int,
    plugin_id: str, 
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_admin)
):
    if plugin_id not in MOCK_PLUGINS:
        raise HTTPException(status_code=404, detail="Plugin not found")
    MOCK_PLUGINS[plugin_id]["enabled"] = False
    return {"status": "disabled"}

@router.post("/install")
async def install_plugin(current_user: User = Depends(get_current_user)):
    return {"status": "Installation requires zip upload implementation"}

@router.delete("/{plugin_id}")
async def remove_plugin(plugin_id: str, current_user: User = Depends(get_current_user)):
    if plugin_id in MOCK_PLUGINS:
        del MOCK_PLUGINS[plugin_id]
    return {"status": "removed"}
