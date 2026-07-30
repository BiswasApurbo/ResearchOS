import uuid
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from researchos.api.database.session import get_db
from researchos.api.database.models import User, PipelineJob
from researchos.api.dependencies import get_current_user, require_project_member
from researchos.api.worker.tasks import run_pipeline_task
from researchos.api.worker.celery_app import celery_app
import redis.asyncio as redis
import os

router = APIRouter(prefix="/projects/{project_id}/jobs", tags=["jobs"])
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

@router.post("/run")
async def run_job(
    project_id: int,
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member),
    db: AsyncSession = Depends(get_db)
):
    job_id = str(uuid.uuid4())
    job = PipelineJob(
        id=job_id,
        project_id=project_id,
        user_id=current_user.id,
        status="PENDING",
        progress=0
    )
    db.add(job)
    await db.commit()
    
    # Queue task with specific job_id
    run_pipeline_task.apply_async(args=[job_id, project_id], task_id=job_id)
    return {"job_id": job_id, "status": "QUEUED"}

@router.get("/")
async def list_jobs(
    project_id: int,
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(PipelineJob).where(PipelineJob.project_id == project_id)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.get("/{job_id}")
async def get_job(
    project_id: int,
    job_id: str,
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(PipelineJob).where(PipelineJob.id == job_id, PipelineJob.project_id == project_id)
    result = await db.execute(stmt)
    job = result.scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.post("/{job_id}/cancel")
async def cancel_job(
    project_id: int,
    job_id: str,
    current_user: User = Depends(get_current_user),
    membership = Depends(require_project_member),
    db: AsyncSession = Depends(get_db)
):
    celery_app.control.revoke(job_id, terminate=True, signal='SIGKILL')
    stmt = select(PipelineJob).where(PipelineJob.id == job_id, PipelineJob.project_id == project_id)
    result = await db.execute(stmt)
    job = result.scalars().first()
    if job:
        job.status = "CANCELLED"
        await db.commit()
    return {"status": "CANCELLED"}

@router.websocket("/ws/{job_id}")
async def job_websocket(websocket: WebSocket, project_id: int, job_id: str):
    await websocket.accept()
    r = redis.from_url(REDIS_URL)
    pubsub = r.pubsub()
    await pubsub.subscribe(f"project:{project_id}:job:{job_id}:updates")
    
    try:
        async for message in pubsub.listen():
            if message['type'] == 'message':
                await websocket.send_text(message['data'].decode('utf-8'))
    except WebSocketDisconnect:
        await pubsub.unsubscribe(f"project:{project_id}:job:{job_id}:updates")
    finally:
        await r.close()
