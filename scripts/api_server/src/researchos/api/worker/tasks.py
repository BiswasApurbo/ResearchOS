import subprocess
import os
import json
import redis
from pathlib import Path
from researchos.api.worker.celery_app import celery_app

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
redis_client = redis.from_url(REDIS_URL)

@celery_app.task(bind=True, retry_backoff=True, max_retries=3)
def run_pipeline_task(self, job_id: str, project_id: int):
    # Notify that the job has started via Redis Pub/Sub
    pubsub_channel = f"project:{project_id}:job:{job_id}:updates"
    
    def emit_progress(progress: float, engine: str, log: str):
        message = json.dumps({
            "status": "RUNNING",
            "progress": progress,
            "current_engine": engine,
            "log": log
        })
        redis_client.publish(pubsub_channel, message)
        
    emit_progress(5.0, "Initialization", "Starting pipeline execution...")
    
    scripts_dir = Path(__file__).parent.parent.parent.parent.parent.parent.parent
    runner_script = scripts_dir / "runner" / "src" / "researchos" / "runner" / "runner" / "run_pipeline.py"
    
    try:
        process = subprocess.Popen(
            ["uv", "run", "python", str(runner_script)],
            cwd=str(scripts_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        for line in iter(process.stdout.readline, ''):
            # Extremely naive progress inference based on logs
            progress = 50.0
            engine = "Processing"
            if "Evidence Engine" in line:
                progress = 20.0
                engine = "Evidence Engine"
            elif "Graph Engine" in line:
                progress = 40.0
                engine = "Graph Engine"
            elif "Synthesis Engine" in line:
                progress = 80.0
                engine = "Synthesis Engine"
                
            emit_progress(progress, engine, line.strip())
            
        process.wait()
        
        if process.returncode == 0:
            msg = json.dumps({"status": "COMPLETED", "progress": 100.0, "log": "Pipeline completed successfully."})
            redis_client.publish(pubsub_channel, msg)
            return {"status": "SUCCESS", "job_id": job_id}
        else:
            msg = json.dumps({"status": "FAILED", "progress": 100.0, "log": f"Process exited with code {process.returncode}"})
            redis_client.publish(pubsub_channel, msg)
            raise Exception("Pipeline execution failed")
            
    except Exception as exc:
        msg = json.dumps({"status": "FAILED", "progress": 100.0, "log": str(exc)})
        redis_client.publish(pubsub_channel, msg)
        raise self.retry(exc=exc)
