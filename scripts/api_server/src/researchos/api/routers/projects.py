from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import List

from researchos.api.database.session import get_db
from researchos.api.database.models import User, Project, ProjectMember
from researchos.api.dependencies import get_current_user

router = APIRouter(prefix="/projects", tags=["projects"])

class ProjectCreate(BaseModel):
    name: str
    description: str | None = None

class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str | None
    owner_id: int

    class Config:
        orm_mode = True

@router.post("/", response_model=ProjectResponse)
async def create_project(
    project_in: ProjectCreate, 
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    project = Project(
        name=project_in.name,
        description=project_in.description,
        owner_id=current_user.id
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    
    # Add owner as admin
    member = ProjectMember(user_id=current_user.id, project_id=project.id, role="Admin")
    db.add(member)
    await db.commit()
    
    return project

@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Project).join(ProjectMember).where(ProjectMember.user_id == current_user.id)
    result = await db.execute(stmt)
    return result.scalars().all()
