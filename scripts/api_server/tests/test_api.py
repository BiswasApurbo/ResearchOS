from fastapi.testclient import TestClient
from researchos.api.app import app
from researchos.api.dependencies import get_current_user, require_project_member
from researchos.api.database.models import User, ProjectMember

client = TestClient(app)

import pytest

def mock_get_current_user():
    return User(id=1, email="test@example.com")

def mock_require_project_member():
    return ProjectMember(user_id=1, project_id=1, role="admin")

@pytest.fixture(autouse=True)
def override_dependencies():
    app.dependency_overrides[get_current_user] = mock_get_current_user
    app.dependency_overrides[require_project_member] = mock_require_project_member
    yield
    app.dependency_overrides.clear()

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
    response = client.post("/projects/1/query/", json={"query": "Test query"})
    assert response.status_code == 200
    assert "results" in response.json() or "answer" in response.json()
