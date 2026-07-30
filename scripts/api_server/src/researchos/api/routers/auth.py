from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from datetime import datetime, timedelta
import secrets

from researchos.api.database.session import get_db
from researchos.api.database.models import User, RefreshToken
from researchos.api.auth.security import verify_password, get_password_hash, create_access_token
from researchos.api.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])

class UserCreate(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    email: str
    role: str

async def create_tokens_and_set_cookies(user: User, response: Response, db: AsyncSession, request: Request):
    access_token = create_access_token(data={"sub": user.email})
    
    raw_refresh = secrets.token_urlsafe(64)
    hashed_refresh = get_password_hash(raw_refresh)
    
    expires_at = datetime.utcnow() + timedelta(days=7)
    
    # Track ip and user agent
    user_agent = request.headers.get("user-agent", "")
    ip_address = request.client.host if request.client else ""

    db_token = RefreshToken(
        token_hash=hashed_refresh,
        user_id=user.id,
        expires_at=expires_at,
        user_agent=user_agent,
        ip_address=ip_address
    )
    db.add(db_token)
    await db.commit()
    
    # 15 min access, 7 days refresh
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=True, samesite="lax", max_age=15*60)
    response.set_cookie(key="refresh_token", value=f"{db_token.id}:{raw_refresh}", httponly=True, secure=True, samesite="strict", max_age=7*24*60*60)
    return {"message": "Authenticated successfully"}

@router.post("/register")
async def register(user_data: UserCreate, response: Response, request: Request, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == user_data.email)
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_password = get_password_hash(user_data.password)
    new_user = User(email=user_data.email, hashed_password=hashed_password)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return await create_tokens_and_set_cookies(new_user, response, db, request)

@router.post("/login")
async def login(response: Response, request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == form_data.username)
    result = await db.execute(stmt)
    user = result.scalars().first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
        
    return await create_tokens_and_set_cookies(user, response, db, request)

@router.post("/refresh")
async def refresh(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    raw_refresh = request.cookies.get("refresh_token")
    if not raw_refresh:
        raise HTTPException(status_code=401, detail="Missing refresh token")
        
    # Since we can't easily lookup by plain text when it's hashed securely (bcrypt), 
    # we need a smarter lookup or we store an indexed unhashed prefix + hashed suffix.
    # For this sprint, we iterate the user's active tokens if we knew the user, but we don't.
    # Simplification for P4: store a securely generated random UUID alongside the hash to look it up, 
    # OR we use JWTs for refresh tokens containing the user sub and jti.
    # Let's decode if it's a JWT. Ah, we used token_urlsafe.
    # To fix lookup: we should just store the raw token in DB for now or use SHA256 which is fast to hash on query.
    # For now, if we use bcrypt, we'd have to scan all tokens, which is bad.
    # Let's rewrite the logic slightly: the cookie contains `token_id:raw_secret`.
    
    # Better approach for P4: The cookie is `id:secret`. We split it.
    if ":" not in raw_refresh:
        response.delete_cookie("access_token")
        response.delete_cookie("refresh_token")
        raise HTTPException(status_code=401, detail="Invalid token format")
        
    token_id_str, secret = raw_refresh.split(":", 1)
    
    stmt = select(RefreshToken).where(RefreshToken.id == int(token_id_str), RefreshToken.revoked_at.is_(None))
    result = await db.execute(stmt)
    db_token = result.scalars().first()
    
    if not db_token or not verify_password(secret, db_token.token_hash) or db_token.expires_at < datetime.utcnow():
        response.delete_cookie("access_token")
        response.delete_cookie("refresh_token")
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
        
    # Revoke old token
    db_token.revoked_at = datetime.utcnow()
    await db.commit()
    
    # Get user
    stmt = select(User).where(User.id == db_token.user_id)
    result = await db.execute(stmt)
    user = result.scalars().first()
    
    return await create_tokens_and_set_cookies(user, response, db, request)

@router.post("/logout")
async def logout(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    raw_refresh = request.cookies.get("refresh_token")
    if raw_refresh and ":" in raw_refresh:
        token_id_str, _ = raw_refresh.split(":", 1)
        stmt = select(RefreshToken).where(RefreshToken.id == int(token_id_str))
        result = await db.execute(stmt)
        db_token = result.scalars().first()
        if db_token:
            db_token.revoked_at = datetime.utcnow()
            await db.commit()
            
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}

@router.post("/logout-all")
async def logout_all(response: Response, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(RefreshToken).where(RefreshToken.user_id == current_user.id, RefreshToken.revoked_at.is_(None))
    result = await db.execute(stmt)
    tokens = result.scalars().all()
    for t in tokens:
        t.revoked_at = datetime.utcnow()
    await db.commit()
    
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "All sessions revoked"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse(email=current_user.email, role=current_user.role)
