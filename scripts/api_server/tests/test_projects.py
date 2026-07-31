import pytest

@pytest.mark.asyncio
async def test_create_project(client):
    register_res = await client.post("/auth/register", json={
        "email": "projectuser@example.com",
        "password": "strongpassword123"
    })
    token = register_res.cookies["access_token"]
    
    response = await client.post(
        "/projects/",
        json={"name": "My New Project", "description": "Test project"},
        cookies={"access_token": token}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "My New Project"
    assert "id" in data

@pytest.mark.asyncio
async def test_list_projects(client):
    register_res = await client.post("/auth/register", json={
        "email": "projectuser2@example.com",
        "password": "strongpassword123"
    })
    token = register_res.cookies["access_token"]
    
    await client.post(
        "/projects/",
        json={"name": "Proj 1"},
        cookies={"access_token": token}
    )
    await client.post(
        "/projects/",
        json={"name": "Proj 2"},
        cookies={"access_token": token}
    )
    
    res = await client.get("/projects/", cookies={"access_token": token})
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 2
    names = [p["name"] for p in data]
    assert "Proj 1" in names
    assert "Proj 2" in names
