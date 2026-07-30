# Quickstart Guide

Get up and running with ResearchOS locally in minutes.

## 1. Clone & Configure
```bash
git clone https://github.com/your-org/researchos.git
cd researchos
cp .env.example .env
```
Edit `.env` to include your desired LLM provider keys (e.g., `OPENAI_API_KEY`).

## 2. Launch
Ensure Docker Desktop is running, then execute:
```bash
docker compose up -d
```

## 3. Access the Dashboard
Navigate to `http://localhost:3000` (or `http://localhost` if routed via Nginx).
1. Click **Sign up** to create your first administrative account.
2. Sign in to access the dashboard.
3. Use the **ResearchOS Assistant** to trigger an initial query and verify the API connection.

## 4. Run a Pipeline
Click **Run Pipeline** in the top right of the dashboard. The Pipeline Monitor will stream WebSocket logs directly from the backend queue.
