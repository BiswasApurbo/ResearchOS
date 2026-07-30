import os
from celery import Celery

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "researchos_worker",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["researchos.api.worker.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
)

# OpenTelemetry Instrumentation for Celery
# from opentelemetry.instrumentation.celery import CeleryInstrumentor
# CeleryInstrumentor().instrument()
