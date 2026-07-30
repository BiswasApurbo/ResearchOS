from fastapi import APIRouter, BackgroundTasks, Depends
from researchos.api.dependencies import get_current_user
from researchos.api.database.models import User
from researchos.api.schemas.requests import SynthesisRequest
from researchos.api.schemas.responses import JobResponse
from researchos.api.jobs.manager import job_manager

router = APIRouter(tags=["Scientific Synthesis"])

@router.post("/review/generate", response_model=JobResponse)
async def generate_review(request: SynthesisRequest, background_tasks: BackgroundTasks, current_user: User = Depends(get_current_user)):
    job_id = job_manager.create_job()
    # In a real implementation, this would trigger just the WritingEngine/SynthesisEngine
    return JobResponse(job_id=job_id, status="ACCEPTED", message="Review generation queued.")

@router.post("/citation/generate")
async def generate_citations(current_user: User = Depends(get_current_user)):
    return {"message": "Citation generation triggered"}
