"""Tests for MCP server."""

import json
import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_limitless_server.server import call_tool, list_tools


@pytest.mark.asyncio
async def test_list_tools():
    """Test listing tools."""
    tools = await list_tools()
    assert len(tools) > 0
    tool_names = [tool.name for tool in tools]
    assert "get_lifelogs" in tool_names
    assert "get_lifelog" in tool_names
    assert "delete_lifelog" in tool_names
    assert "get_chats" in tool_names
    assert "get_chat" in tool_names
    assert "delete_chat" in tool_names


@pytest.mark.asyncio
async def test_call_tool_get_lifelogs():
    """Test calling get_lifelogs tool."""
    with patch.dict(os.environ, {"LIMITLESS_API_KEY": "test-key"}):
        with patch("mcp_limitless_server.server.LimitlessClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.get_lifelogs = AsyncMock(
                return_value={"data": {"lifelogs": []}, "meta": {}}
            )
            mock_client.close = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await call_tool("get_lifelogs", {"limit": 10})

            assert len(result) == 1
            assert result[0].type == "text"
            data = json.loads(result[0].text)
            assert "data" in data


@pytest.mark.asyncio
async def test_call_tool_missing_api_key():
    """Test calling tool without API key."""
    with patch.dict(os.environ, {}, clear=True):
        result = await call_tool("get_lifelogs", {})

        assert len(result) == 1
        assert result[0].type == "text"
        data = json.loads(result[0].text)
        assert "error" in data
        assert "LIMITLESS_API_KEY" in data["error"]


@pytest.mark.asyncio
async def test_call_tool_unknown_tool():
    """Test calling unknown tool."""
    with patch.dict(os.environ, {"LIMITLESS_API_KEY": "test-key"}):
        result = await call_tool("unknown_tool", {})

        assert len(result) == 1
        assert result[0].type == "text"
        data = json.loads(result[0].text)
        assert "error" in data

