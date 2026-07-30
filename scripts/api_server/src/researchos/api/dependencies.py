from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from researchos.api.database.session import get_db
from researchos.api.database.models import User
from researchos.api.auth.security import decode_access_token

async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    token = request.cookies.get("access_token")
    if not token:
        # Fallback for swagger UI or programmatic API access if needed, but primary is cookie
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
        else:
            raise credentials_exception

    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    email: str = payload.get("sub")
    if email is None:
        raise credentials_exception

    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalars().first()
    
    if user is None:
        raise credentials_exception
    return user

def require_project_role(allowed_roles: list[str]):
    async def role_checker(
        project_id: int, 
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        from researchos.api.database.models import ProjectMember
        stmt = select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        )
        result = await db.execute(stmt)
        member = result.scalars().first()
        if not member:
            raise HTTPException(status_code=403, detail="Forbidden: Not a member of this project")
        
        if member.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Forbidden: Insufficient project permissions")
            
        return member
    return role_checker

require_project_admin = require_project_role(["Owner", "Admin"])
require_project_member = require_project_role(["Owner", "Admin", "Research Lead", "Researcher", "Reviewer", "Viewer"])
