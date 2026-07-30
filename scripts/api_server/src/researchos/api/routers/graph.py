from fastapi import APIRouter, Depends
from researchos.api.dependencies import get_current_user, require_project_member
from researchos.api.database.models import User

router = APIRouter(prefix="/projects/{project_id}/graph", tags=["Knowledge Graph"])

@router.get("/")
async def get_graph(
    project_id: int,
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member)
):
    return {"nodes": [], "edges": []}

@router.get("/node/{node_id}")
async def get_node(
    project_id: int, 
    node_id: str, 
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member)
):
    return {"node_id": node_id, "project_id": project_id, "data": {"type": "Entity"}}

@router.get("/neighbors/{node_id}")
async def get_neighbors(
    project_id: int, 
    node_id: str, 
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member)
):
    return {"node_id": node_id, "project_id": project_id, "neighbors": []}

@router.get("/taxonomy")
async def get_taxonomy(current_user: User = Depends(get_current_user)):
    return {"message": "Taxonomy endpoint stub", "hierarchy": {}}
