import pytest

@pytest.mark.asyncio
async def test_register(client):
    response = await client.post("/auth/register", json={
        "email": "testuser@example.com",
        "password": "strongpassword123"
    })
    assert response.status_code == 200
    assert "Authenticated successfully" in response.json()["message"]
    
    # Check if access token is set in cookies
    assert "access_token" in response.cookies
    assert "refresh_token" in response.cookies

@pytest.mark.asyncio
async def test_register_duplicate(client):
    await client.post("/auth/register", json={
        "email": "testuser@example.com",
        "password": "strongpassword123"
    })
    response = await client.post("/auth/register", json={
        "email": "testuser@example.com",
        "password": "differentpassword"
    })
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]

@pytest.mark.asyncio
async def test_login(client):
    await client.post("/auth/register", json={
        "email": "testuser2@example.com",
        "password": "strongpassword123"
    })
    
    # Test valid login
    response = await client.post("/auth/login", data={
        "username": "testuser2@example.com",
        "password": "strongpassword123"
    })
    assert response.status_code == 200
    assert "access_token" in response.cookies
    
    # Test invalid login
    invalid_response = await client.post("/auth/login", data={
        "username": "testuser2@example.com",
        "password": "wrongpassword"
    })
    assert invalid_response.status_code == 401

@pytest.mark.asyncio
async def test_refresh(client):
    register_res = await client.post("/auth/register", json={
        "email": "testuser3@example.com",
        "password": "strongpassword123"
    })
    assert "refresh_token" in register_res.cookies
    
    # Call refresh
    refresh_res = await client.post("/auth/refresh", cookies={
        "refresh_token": register_res.cookies["refresh_token"]
    })
    assert refresh_res.status_code == 200
    assert "access_token" in refresh_res.cookies
    assert "refresh_token" in refresh_res.cookies
    
    # Verify the old refresh token is revoked
    refresh_again = await client.post("/auth/refresh", cookies={
        "refresh_token": register_res.cookies["refresh_token"]
    })
    assert refresh_again.status_code == 401

@pytest.mark.asyncio
async def test_refresh_missing_token(client):
    response = await client.post("/auth/refresh")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_logout(client):
    register_res = await client.post("/auth/register", json={
        "email": "testuser4@example.com",
        "password": "strongpassword123"
    })
    
    response = await client.post("/auth/logout", cookies={
        "refresh_token": register_res.cookies["refresh_token"]
    })
    assert response.status_code == 200
    # Next refresh should fail
    refresh_res = await client.post("/auth/refresh", cookies={
        "refresh_token": register_res.cookies["refresh_token"]
    })
    assert refresh_res.status_code == 401

@pytest.mark.asyncio
async def test_me_unauthenticated(client):
    response = await client.get("/auth/me")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_logout_all(client):
    # Register to get tokens
    register_res = await client.post("/auth/register", json={
        "email": "testuser5@example.com",
        "password": "strongpassword123"
    })
    
    # Since logout-all requires auth, we need to pass access_token
    # Instead of mocking auth, we can pass the real access_token
    # But since cookie auth is used, we just set the cookie
    response = await client.post("/auth/logout-all", cookies={
        "access_token": register_res.cookies["access_token"]
    })
    assert response.status_code == 200
    
    # Now trying to refresh should fail
    refresh_res = await client.post("/auth/refresh", cookies={
        "refresh_token": register_res.cookies["refresh_token"]
    })
    assert refresh_res.status_code == 401


@pytest.mark.asyncio
async def test_login_invalid(client):
    response = await client.post(
        "/auth/login",
        data={"username": "wrong@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    
@pytest.mark.asyncio
async def test_refresh_missing(client):
    response = await client.post("/auth/refresh")
    assert response.status_code == 401
    
@pytest.mark.asyncio
async def test_refresh_invalid_format(client):
    client.cookies.set("refresh_token", "invalid_no_colon")
    response = await client.post("/auth/refresh")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_refresh_invalid_secret(client):
    # register to get a valid token_id
    register_res = await client.post("/auth/register", json={
        "email": "refresh_invalid@example.com",
        "password": "strongpassword123"
    })
    token = register_res.cookies["refresh_token"]
    token_id = token.split(":")[0]
    
    client.cookies.set("refresh_token", f"{token_id}:wrongsecret")
    response = await client.post("/auth/refresh")
    assert response.status_code == 401
    
@pytest.mark.asyncio
async def test_logout_invalid_token(client):
    client.cookies.set("refresh_token", "99999:some_secret")
    response = await client.post("/auth/logout")
    assert response.status_code == 200 # Logout ignores invalid tokens

@pytest.mark.asyncio
async def test_me_authenticated(client):
    register_res = await client.post("/auth/register", json={
        "email": "testuser6@example.com",
        "password": "strongpassword123"
    })
    response = await client.get("/auth/me", cookies={
        "access_token": register_res.cookies["access_token"]
    })
    assert response.status_code == 200
    assert response.json()["email"] == "testuser6@example.com"
