# Deployment Guide

## Prerequisites
- Docker & Docker Compose (v2)
- Node.js 18+ (if building the frontend natively)
- Python 3.10+ (if running backend natively)

## Environment Setup
1. Copy `.env.example` to `.env`.
2. Populate the `.env` file with secure production values (especially `SECRET_KEY`, `DATABASE_URL`, and API keys).

## Docker Compose Deployment (Recommended)
ResearchOS is designed to run entirely via Docker Compose.

```bash
docker compose up -d --build
```

This will spin up:
- `postgres`: The main relational database.
- `redis`: Used for the Celery task queue and WebSocket PubSub.
- `backend`: The FastAPI application server.
- `celery-worker`: Background job processing.
- `frontend`: The Next.js dashboard.
- `nginx`: Reverse proxy routing `/api` to the backend and `/` to the frontend.

## Health Checks
After deployment, ensure containers are healthy:
```bash
docker compose ps
```
Verify the dashboard is accessible via port 80/443 on your configured domain.

## Scaling
The Celery worker can be scaled horizontally for parallel processing of research pipelines:
```bash
docker compose up -d --scale celery-worker=3
```
