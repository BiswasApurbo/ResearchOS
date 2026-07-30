import asyncio
from pathlib import Path
from researchos.api.jobs.manager import job_manager, JobStatus

async def execute_pipeline_background(job_id: str):
    """
    Executes the pipeline runner as a background subprocess.
    """
    job_manager.update_job(job_id, JobStatus.RUNNING.value, 10.0)
    
    # Path to the actual runner script in the workspace
    # Since api_server is in scripts/api_server, the scripts directory is the parent.
    scripts_dir = Path(__file__).parent.parent.parent.parent.parent.parent
    runner_script = scripts_dir / "runner" / "src" / "researchos" / "runner" / "runner" / "run_pipeline.py"
    
    try:
        # We run the command asynchronously
        process = await asyncio.create_subprocess_exec(
            "uv", "run", "python", str(runner_script),
            cwd=str(scripts_dir),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            job_manager.update_job(
                job_id, 
                JobStatus.COMPLETED.value, 
                100.0, 
                results_location=str(scripts_dir / "UnifiedExecutionManifest.json")
            )
        else:
            job_manager.update_job(
                job_id, 
                JobStatus.FAILED.value, 
                100.0, 
                error=stderr.decode()
            )
            
    except Exception as e:
        job_manager.update_job(job_id, JobStatus.FAILED.value, 100.0, error=str(e))
