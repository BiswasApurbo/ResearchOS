import pytest
from fastapi import Request
from researchos.api.dependencies import get_current_user, require_project_role
from researchos.api.auth.security import create_access_token

@pytest.mark.asyncio
async def test_auth_header(client):
    # Register to get valid user in DB
    await client.post("/auth/register", json={
        "email": "headeruser@example.com",
        "password": "strongpassword123"
    })
    
    # Generate token
    token = create_access_token(data={"sub": "headeruser@example.com"})
    
    # Make request with header instead of cookie
    res = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200

@pytest.mark.asyncio
async def test_token_no_sub(client):
    token = create_access_token(data={"other": "data"})
    res = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 401

@pytest.mark.asyncio
async def test_token_user_not_found(client):
    token = create_access_token(data={"sub": "notindb@example.com"})
    res = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 401

@pytest.mark.asyncio
async def test_insufficient_permissions(client):
    # Test require_project_role
    register_res = await client.post("/auth/register", json={
        "email": "lowpriv@example.com",
        "password": "strongpassword123"
    })
    token = register_res.cookies["access_token"]
    
    # Create project
    proj_res = await client.post(
        "/projects/",
        json={"name": "My Proj"},
        cookies={"access_token": token}
    )
    proj_id = proj_res.json()["id"]
    
    # By default, owner is Admin. Let's change the role in DB.
    # Actually, let's just make a new endpoint that requires a role we don't have.
    # The simplest way is to manually override the role in the mock?
    # Or test_plugins.py has a 'disable' endpoint that requires 'require_project_admin'.
    # So if we make another user who is just a 'Viewer', it would fail.
    # But since we have a global mock for require_project_admin now, this won't work easily.
    # Wait, the global mock only applies to test_jobs and test_plugins.
    # In test_dependencies, it uses the real DB!
    # So if we create a second user, they are NOT a member of proj_id!
    
    user2_res = await client.post("/auth/register", json={
        "email": "user2@example.com",
        "password": "strongpassword123"
    })
    token2 = user2_res.cookies["access_token"]
    
    # User2 trying to disable a plugin (requires Admin) in Proj 1
    # User2 is not even a member, so they get 403.
    res2 = await client.post(
        f"/projects/{proj_id}/plugins/com.example.summary/disable",
        cookies={"access_token": token2}
    )
    assert res2.status_code == 403
