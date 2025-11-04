"""Tests for Limitless API client."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from mcp_limitless_server.client import LimitlessClient


@pytest.fixture
def client():
    """Create a test client."""
    return LimitlessClient(api_key="test-api-key")


@pytest.mark.asyncio
async def test_get_lifelogs(client):
    """Test getting lifelogs."""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": {"lifelogs": []},
        "meta": {"lifelogs": {"count": 0, "nextCursor": None}},
    }
    mock_response.raise_for_status = MagicMock()

    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response
        result = await client.get_lifelogs(limit=10)

        assert "data" in result
        assert "meta" in result
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert call_args[0][0] == "/v1/lifelogs"
        assert call_args[1]["params"]["limit"] == 10


@pytest.mark.asyncio
async def test_get_lifelog(client):
    """Test getting a single lifelog."""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": {"lifelog": {"id": "test-id", "title": "Test"}},
    }
    mock_response.raise_for_status = MagicMock()

    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response
        result = await client.get_lifelog("test-id")

        assert "data" in result
        mock_get.assert_called_once()
        assert "/v1/lifelogs/test-id" in mock_get.call_args[0]


@pytest.mark.asyncio
async def test_delete_lifelog(client):
    """Test deleting a lifelog."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"success": True}
    mock_response.raise_for_status = MagicMock()

    with patch.object(client.client, "delete", new_callable=AsyncMock) as mock_delete:
        mock_delete.return_value = mock_response
        result = await client.delete_lifelog("test-id")

        assert result["success"] is True
        mock_delete.assert_called_once()


@pytest.mark.asyncio
async def test_get_chats(client):
    """Test getting chats."""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": {"chats": []},
        "meta": {"chats": {"count": 0, "nextCursor": None}},
    }
    mock_response.raise_for_status = MagicMock()

    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response
        result = await client.get_chats(limit=10)

        assert "data" in result
        assert "meta" in result
        mock_get.assert_called_once()


@pytest.mark.asyncio
async def test_get_chat(client):
    """Test getting a single chat."""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": {"chat": {"id": "test-id", "summary": "Test"}},
    }
    mock_response.raise_for_status = MagicMock()

    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response
        result = await client.get_chat("test-id")

        assert "data" in result
        mock_get.assert_called_once()


@pytest.mark.asyncio
async def test_delete_chat(client):
    """Test deleting a chat."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": {"success": True}}
    mock_response.raise_for_status = MagicMock()

    with patch.object(client.client, "delete", new_callable=AsyncMock) as mock_delete:
        mock_delete.return_value = mock_response
        result = await client.delete_chat("test-id")

        assert result["data"]["success"] is True
        mock_delete.assert_called_once()


@pytest.mark.asyncio
async def test_close(client):
    """Test closing the client."""
    with patch.object(client.client, "aclose", new_callable=AsyncMock) as mock_close:
        await client.close()
        mock_close.assert_called_once()

