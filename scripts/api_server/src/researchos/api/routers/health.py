import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from researchos.api.schemas.responses import HealthResponse
from researchos.api.config import settings
from researchos.api.database.session import get_db
import redis.asyncio as redis

router = APIRouter(tags=["System"])
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="OK",
        version=settings.API_VERSION
    )

@router.get("/live")
async def liveness_check():
    return {"status": "alive"}

@router.get("/ready")
async def readiness_check(db: AsyncSession = Depends(get_db)):
    try:
        # Check Database
        await db.execute(text("SELECT 1"))
        
        # Check Redis
        r = redis.from_url(REDIS_URL)
        await r.ping()
        await r.close()
        
        return {"status": "ready"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service Unavailable: {str(e)}")
