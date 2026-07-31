import pytest
from unittest.mock import patch, AsyncMock

@pytest.mark.asyncio
async def test_liveness(client):
    response = await client.get("/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}

@pytest.mark.asyncio
async def test_readiness_success(client):
    with patch("redis.asyncio.from_url") as mock_redis:
        mock_instance = AsyncMock()
        mock_instance.ping.return_value = True
        mock_redis.return_value = mock_instance
        
        response = await client.get("/ready")
        assert response.status_code == 200
        assert response.json() == {"status": "ready"}

@pytest.mark.asyncio
async def test_readiness_failure(client):
    with patch("redis.asyncio.from_url") as mock_redis:
        mock_instance = AsyncMock()
        mock_instance.ping.side_effect = Exception("Redis connection failed")
        mock_redis.return_value = mock_instance
        
        response = await client.get("/ready")
        assert response.status_code == 503
        assert "Service Unavailable" in response.json()["detail"]
