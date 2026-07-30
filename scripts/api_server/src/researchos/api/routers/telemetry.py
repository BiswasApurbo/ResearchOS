from fastapi import APIRouter
from researchos.api.schemas.responses import MetricsResponse
from researchos.api.jobs.manager import job_manager
import time

router = APIRouter(tags=["Telemetry"])
start_time = time.time()

@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    job_metrics = job_manager.get_metrics()
    return MetricsResponse(
        active_jobs=job_metrics["active_jobs"],
        completed_jobs=job_metrics["completed_jobs"],
        failed_jobs=job_metrics["failed_jobs"],
        uptime_seconds=time.time() - start_time
    )
