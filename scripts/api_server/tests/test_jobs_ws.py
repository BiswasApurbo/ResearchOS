import pytest
from fastapi.testclient import TestClient
from researchos.api.app import app
from unittest.mock import patch, AsyncMock, MagicMock

def test_websocket():
    client = TestClient(app)
    
    class MockPubSub:
        async def subscribe(self, channel):
            pass
        async def unsubscribe(self, channel):
            pass
        async def listen(self):
            yield {"type": "message", "data": b"Hello"}
            # close websocket by raising disconnect
            from fastapi import WebSocketDisconnect
            raise WebSocketDisconnect()

    with patch("redis.asyncio.from_url") as mock_redis:
        mock_instance = MagicMock()
        mock_pubsub = MockPubSub()
        mock_instance.pubsub.return_value = mock_pubsub
        
        # AsyncMock for close
        mock_instance.close = AsyncMock()
        mock_redis.return_value = mock_instance
        
        with client.websocket_connect("/projects/1/jobs/ws/123") as websocket:
            data = websocket.receive_text()
            assert data == "Hello"
