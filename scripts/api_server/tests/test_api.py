from fastapi.testclient import TestClient
from researchos.api.app import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "OK"

def test_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "uptime_seconds" in data
    assert data["active_jobs"] >= 0

def test_pipeline_run():
    response = client.post("/pipeline/run")
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    job_id = data["job_id"]
    
    # Check status
    status_response = client.get(f"/pipeline/status/{job_id}")
    assert status_response.status_code == 200
    assert status_response.json()["status"] in ["PENDING", "RUNNING", "COMPLETED", "FAILED"]

def test_query():
    response = client.post("/query", json={"query": "Test query"})
    assert response.status_code == 200
    assert "results" in response.json()
