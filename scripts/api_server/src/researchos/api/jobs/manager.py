import uuid
from typing import Dict
from enum import Enum
from researchos.api.schemas.responses import StatusResponse

class JobStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class JobManager:
    def __init__(self):
        self.jobs: Dict[str, StatusResponse] = {}

    def create_job(self) -> str:
        job_id = str(uuid.uuid4())
        self.jobs[job_id] = StatusResponse(
            job_id=job_id,
            status=JobStatus.PENDING.value,
            progress=0.0
        )
        return job_id

    def update_job(self, job_id: str, status: str, progress: float, error: str = None, results_location: str = None):
        if job_id in self.jobs:
            self.jobs[job_id].status = status
            self.jobs[job_id].progress = progress
            if error:
                self.jobs[job_id].error = error
            if results_location:
                self.jobs[job_id].results_location = results_location

    def get_job(self, job_id: str) -> StatusResponse:
        return self.jobs.get(job_id)

    def get_metrics(self) -> dict:
        total = len(self.jobs)
        active = sum(1 for j in self.jobs.values() if j.status in [JobStatus.PENDING.value, JobStatus.RUNNING.value])
        completed = sum(1 for j in self.jobs.values() if j.status == JobStatus.COMPLETED.value)
        failed = sum(1 for j in self.jobs.values() if j.status == JobStatus.FAILED.value)
        return {
            "total_jobs": total,
            "active_jobs": active,
            "completed_jobs": completed,
            "failed_jobs": failed
        }

job_manager = JobManager()
