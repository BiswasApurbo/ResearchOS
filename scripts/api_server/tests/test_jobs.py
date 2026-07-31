import pytest
import json
from unittest.mock import patch
from researchos.api.app import app
from researchos.api.dependencies import require_project_member, require_project_admin
from researchos.api.database.models import ProjectMember

@pytest.fixture(autouse=True)
def mock_project_member():
    def mock_member():
        return ProjectMember(user_id=1, project_id=1, role="Admin")
    
    app.dependency_overrides[require_project_member] = mock_member
    app.dependency_overrides[require_project_admin] = mock_member
    yield
    app.dependency_overrides.pop(require_project_member, None)
    app.dependency_overrides.pop(require_project_admin, None)



@pytest.mark.asyncio
async def test_run_job(client):
    # Register to get tokens
    register_res = await client.post("/auth/register", json={
        "email": "jobsuser@example.com",
        "password": "strongpassword123"
    })
    
    with patch("researchos.api.routers.jobs.run_pipeline_task.apply_async") as mock_apply:
        response = await client.post(
            "/projects/1/jobs/run",
            cookies={"access_token": register_res.cookies["access_token"]}
        )
        assert response.status_code == 200
        assert "job_id" in response.json()
        assert response.json()["status"] == "QUEUED"
        mock_apply.assert_called_once()

@pytest.mark.asyncio
async def test_list_jobs(client):
    # Register to get tokens
    register_res = await client.post("/auth/register", json={
        "email": "jobsuser2@example.com",
        "password": "strongpassword123"
    })
    
    response = await client.get(
        "/projects/1/jobs/",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.asyncio
async def test_get_job(client):
    register_res = await client.post("/auth/register", json={
        "email": "jobsuser3@example.com",
        "password": "strongpassword123"
    })
    
    with patch("researchos.api.routers.jobs.run_pipeline_task.apply_async"):
        run_res = await client.post(
            "/projects/1/jobs/run",
            cookies={"access_token": register_res.cookies["access_token"]}
        )
        job_id = run_res.json()["job_id"]
        
    response = await client.get(
        f"/projects/1/jobs/{job_id}",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert response.status_code == 200
    assert response.json()["id"] == job_id
    
    # invalid job_id
    bad_res = await client.get(
        "/projects/1/jobs/invalid-id",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert bad_res.status_code == 404

@pytest.mark.asyncio
async def test_cancel_job(client):
    register_res = await client.post("/auth/register", json={
        "email": "jobsuser4@example.com",
        "password": "strongpassword123"
    })
    
    with patch("researchos.api.routers.jobs.run_pipeline_task.apply_async"):
        run_res = await client.post(
            "/projects/1/jobs/run",
            cookies={"access_token": register_res.cookies["access_token"]}
        )
        job_id = run_res.json()["job_id"]
        
    with patch("researchos.api.routers.jobs.celery_app.control.revoke") as mock_revoke:
        response = await client.post(
            f"/projects/1/jobs/{job_id}/cancel",
            cookies={"access_token": register_res.cookies["access_token"]}
        )
        assert response.status_code == 200
        assert response.json()["status"] == "CANCELLED"
        mock_revoke.assert_called_once_with(job_id, terminate=True, signal='SIGKILL')
        
    # Check status changed
    get_res = await client.get(
        f"/projects/1/jobs/{job_id}",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert get_res.json()["status"] == "CANCELLED"
