import pytest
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
async def test_list_plugins(client):
    register_res = await client.post("/auth/register", json={
        "email": "pluginuser@example.com",
        "password": "strongpassword123"
    })
    # List plugins
    response = await client.get(
        "/projects/1/plugins",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert response.status_code == 200
    assert "com.example.summary" in response.json()

@pytest.mark.asyncio
async def test_get_plugin(client):
    register_res = await client.post("/auth/register", json={
        "email": "pluginuser2@example.com",
        "password": "strongpassword123"
    })
    response = await client.get(
        "/projects/1/plugins/com.example.summary",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert response.status_code == 200
    assert response.json()["enabled"] is True

    # invalid plugin
    invalid_res = await client.get(
        "/projects/1/plugins/invalid-plugin",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert invalid_res.status_code == 404

@pytest.mark.asyncio
async def test_enable_disable_plugin(client):
    # Register to get tokens
    register_res = await client.post("/auth/register", json={
        "email": "pluginadmin@example.com",
        "password": "strongpassword123"
    })
    response = await client.post(
        "/projects/1/plugins/com.example.summary/disable",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "disabled"
    
    # invalid plugin
    invalid_res = await client.post(
        "/projects/1/plugins/invalid-plugin/disable",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert invalid_res.status_code == 404
    
    response2 = await client.post(
        "/projects/1/plugins/com.example.summary/enable",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert response2.status_code == 200
    assert response2.json()["status"] == "enabled"
    
    invalid_res2 = await client.post(
        "/projects/1/plugins/invalid-plugin/enable",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert invalid_res2.status_code == 404

@pytest.mark.asyncio
async def test_install_and_remove(client):
    register_res = await client.post("/auth/register", json={
        "email": "plugininstall@example.com",
        "password": "strongpassword123"
    })
    
    res = await client.post(
        "/projects/1/plugins/install",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert res.status_code == 200
    
    res2 = await client.delete(
        "/projects/1/plugins/com.example.summary",
        cookies={"access_token": register_res.cookies["access_token"]}
    )
    assert res2.status_code == 200
