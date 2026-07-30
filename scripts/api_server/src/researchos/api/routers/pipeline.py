from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from researchos.api.dependencies import get_current_user
from researchos.api.database.models import User
from researchos.api.schemas.responses import JobResponse, StatusResponse
from researchos.api.jobs.manager import job_manager
from researchos.api.services.pipeline_runner import execute_pipeline_background

router = APIRouter(prefix="/pipeline", tags=["Pipeline Execution"])

@router.post("/run", response_model=JobResponse)
async def run_pipeline(background_tasks: BackgroundTasks, current_user: User = Depends(get_current_user)):
    job_id = job_manager.create_job()
    background_tasks.add_task(execute_pipeline_background, job_id)
    return JobResponse(
        job_id=job_id,
        status="ACCEPTED",
        message="Pipeline execution started in the background."
    )

@router.get("/status/{job_id}", response_model=StatusResponse)
async def get_job_status(job_id: str, current_user: User = Depends(get_current_user)):
    job = job_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
