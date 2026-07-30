from pydantic import BaseModel
from typing import Optional

class JobResponse(BaseModel):
    job_id: str
    status: str
    message: str

class StatusResponse(BaseModel):
    job_id: str
    status: str
    progress: float
    estimated_completion: Optional[str] = None
    results_location: Optional[str] = None
    error: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    version: str

class MetricsResponse(BaseModel):
    active_jobs: int
    completed_jobs: int
    failed_jobs: int
    uptime_seconds: float
