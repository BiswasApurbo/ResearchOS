from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Routers
from researchos.api.routers import health, pipeline, query, graph, synthesis, ingestion, telemetry, auth, projects, jobs, plugins

# TODO: Re-enable telemetry once prometheus_client and opentelemetry are added to pyproject.toml
# from prometheus_client import make_asgi_app
# from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
# from opentelemetry import trace
# from opentelemetry.sdk.trace import TracerProvider
# from opentelemetry.sdk.resources import Resource
# from opentelemetry.exporter.prometheus import PrometheusMetricReader
# from opentelemetry.sdk.metrics import MeterProvider
# from opentelemetry import metrics

from researchos.api.config import settings

# Configure OpenTelemetry Tracing
# resource = Resource(attributes={"service.name": "researchos-api"})
# trace.set_tracer_provider(TracerProvider(resource=resource))

# Configure OpenTelemetry Metrics (Exposed via Prometheus)
# metric_reader = PrometheusMetricReader()
# meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
# metrics.set_meter_provider(meter_provider)

app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add Prometheus Metrics Endpoint
# metrics_app = make_asgi_app()
# app.mount("/metrics", metrics_app)

# Instrument FastAPI for OpenTelemetry
# FastAPIInstrumentor.instrument_app(app)

# Include Routers
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(jobs.router)
app.include_router(health.router)
app.include_router(pipeline.router)
app.include_router(query.router)
app.include_router(graph.router)
app.include_router(synthesis.router)
app.include_router(ingestion.router)
app.include_router(telemetry.router)
app.include_router(plugins.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("researchos.api.app:app", host="0.0.0.0", port=8000, reload=True)
