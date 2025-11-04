"""MCP server implementation for Limitless API."""

import asyncio
import base64
import json
import os
from typing import Any

import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import LimitlessClient

# Initialize the server
server = Server("limitless-mcp-server")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="get_lifelogs",
            description="Get a list of lifelogs with optional filtering. Supports pagination, date/time filtering, search, and more.",
            inputSchema={
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone specifier. If missing, UTC is used.",
                    },
                    "date": {
                        "type": "string",
                        "format": "date",
                        "description": "Will return all entries beginning on a date in the given timezone (YYYY-MM-DD).",
                    },
                    "start": {
                        "type": "string",
                        "format": "date-time",
                        "description": "Start datetime in modified ISO-8601 format (YYYY-MM-DD or YYYY-MM-DD HH:mm:SS).",
                    },
                    "end": {
                        "type": "string",
                        "format": "date-time",
                        "description": "End datetime in modified ISO-8601 format (YYYY-MM-DD or YYYY-MM-DD HH:mm:SS).",
                    },
                    "cursor": {
                        "type": "string",
                        "description": "Cursor for pagination to retrieve the next set of entries.",
                    },
                    "direction": {
                        "type": "string",
                        "enum": ["asc", "desc"],
                        "default": "desc",
                        "description": "Sort direction for entries.",
                    },
                    "include_markdown": {
                        "type": "boolean",
                        "default": False,
                        "description": "Whether to include markdown content in the response. Default is False to reduce response size.",
                    },
                    "include_headings": {
                        "type": "boolean",
                        "default": True,
                        "description": "Whether to include headings in the response.",
                    },
                    "is_starred": {
                        "type": "boolean",
                        "description": "Filter entries by their starred status.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of entries to return. Upper limit is 100. Default is 100 if not specified.",
                        "default": 100,
                    },
                    "include_contents": {
                        "type": "boolean",
                        "default": False,
                        "description": "Whether to include structured contents in the response. Default is False to reduce response size. Note that contents are automatically excluded when more than 25 results are returned, regardless of this parameter.",
                    },
                    "search": {
                        "type": "string",
                        "description": "Search query to perform hybrid search across lifelogs.",
                    },
                },
            },
        ),
        Tool(
            name="get_lifelog",
            description="Get a single lifelog entry by its unique identifier.",
            inputSchema={
                "type": "object",
                "properties": {
                    "lifelog_id": {
                        "type": "string",
                        "description": "Unique identifier of the lifelog to retrieve.",
                    },
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone specifier. If missing, UTC is used.",
                    },
                    "include_markdown": {
                        "type": "boolean",
                        "default": True,
                        "description": "Whether to include markdown content in the response.",
                    },
                    "include_headings": {
                        "type": "boolean",
                        "default": True,
                        "description": "Whether to include headings in the response.",
                    },
                    "include_contents": {
                        "type": "boolean",
                        "default": True,
                        "description": "Whether to include structured contents in the response.",
                    },
                },
                "required": ["lifelog_id"],
            },
        ),
        Tool(
            name="delete_lifelog",
            description="Delete a lifelog entry by its unique identifier.",
            inputSchema={
                "type": "object",
                "properties": {
                    "lifelog_id": {
                        "type": "string",
                        "description": "Unique identifier of the lifelog to delete.",
                    },
                },
                "required": ["lifelog_id"],
            },
        ),
        Tool(
            name="get_chats",
            description="Get a list of chats (ask-ai conversations) for the authenticated user. Supports pagination.",
            inputSchema={
                "type": "object",
                "properties": {
                    "cursor": {
                        "type": "string",
                        "description": "Cursor for pagination to retrieve the next set of chats.",
                    },
                    "direction": {
                        "type": "string",
                        "enum": ["asc", "desc"],
                        "default": "desc",
                        "description": "Sort direction for chats.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of chats to return. Upper limit is 100.",
                    },
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone specifier. If missing, UTC is used.",
                    },
                    "is_scheduled": {
                        "type": "boolean",
                        "description": "When true, only return chats generated by scheduled prompts; when false, only non-scheduled chats.",
                    },
                    "global_prompt_id": {
                        "type": "string",
                        "description": "Filter to chats generated by scheduled prompts that match the given globalPromptId.",
                    },
                },
            },
        ),
        Tool(
            name="get_chat",
            description="Get a single chat (ask-ai conversation) by its unique identifier.",
            inputSchema={
                "type": "object",
                "properties": {
                    "chat_id": {
                        "type": "string",
                        "description": "Unique identifier of the chat to retrieve.",
                    },
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone specifier. If missing, UTC is used.",
                    },
                },
                "required": ["chat_id"],
            },
        ),
        Tool(
            name="delete_chat",
            description="Delete a chat (ask-ai conversation) by its unique identifier.",
            inputSchema={
                "type": "object",
                "properties": {
                    "chat_id": {
                        "type": "string",
                        "description": "Unique identifier of the chat to delete.",
                    },
                },
                "required": ["chat_id"],
            },
        ),
        Tool(
            name="download_audio",
            description="Download audio from your Pendant as Ogg Opus files for a specific time range. The requested time range must be 2 hours (7,200,000 ms) or less.",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_ms": {
                        "type": "integer",
                        "description": "Start time in milliseconds. Must be non-negative and less than end_ms.",
                    },
                    "end_ms": {
                        "type": "integer",
                        "description": "End time in milliseconds. Must be non-negative and greater than start_ms. The duration between start_ms and end_ms cannot exceed 2 hours (7,200,000 ms).",
                    },
                    "audio_source": {
                        "type": "string",
                        "enum": ["pendant"],
                        "default": "pendant",
                        "description": "Audio source to download from.",
                    },
                },
                "required": ["start_ms", "end_ms"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls."""
    api_key = os.getenv("LIMITLESS_API_KEY")
    if not api_key:
        return [
            TextContent(
                type="text",
                text=json.dumps(
                    {"error": "LIMITLESS_API_KEY environment variable is not set"},
                    indent=2,
                ),
            )
        ]

    client = LimitlessClient(api_key)
    try:
        if name == "get_lifelogs":
            result = await client.get_lifelogs(
                timezone=arguments.get("timezone"),
                date=arguments.get("date"),
                start=arguments.get("start"),
                end=arguments.get("end"),
                cursor=arguments.get("cursor"),
                direction=arguments.get("direction", "desc"),
                include_markdown=arguments.get("include_markdown", False),
                include_headings=arguments.get("include_headings", True),
                is_starred=arguments.get("is_starred"),
                limit=arguments.get("limit", 100),
                include_contents=arguments.get("include_contents", False),
                search=arguments.get("search"),
            )
        elif name == "get_lifelog":
            result = await client.get_lifelog(
                lifelog_id=arguments["lifelog_id"],
                timezone=arguments.get("timezone"),
                include_markdown=arguments.get("include_markdown", True),
                include_headings=arguments.get("include_headings", True),
                include_contents=arguments.get("include_contents", True),
            )
        elif name == "delete_lifelog":
            result = await client.delete_lifelog(arguments["lifelog_id"])
        elif name == "get_chats":
            result = await client.get_chats(
                cursor=arguments.get("cursor"),
                direction=arguments.get("direction", "desc"),
                limit=arguments.get("limit"),
                timezone=arguments.get("timezone"),
                is_scheduled=arguments.get("is_scheduled"),
                global_prompt_id=arguments.get("global_prompt_id"),
            )
        elif name == "get_chat":
            result = await client.get_chat(
                chat_id=arguments["chat_id"],
                timezone=arguments.get("timezone"),
            )
        elif name == "delete_chat":
            result = await client.delete_chat(arguments["chat_id"])
        elif name == "download_audio":
            audio_data = await client.download_audio(
                start_ms=arguments["start_ms"],
                end_ms=arguments["end_ms"],
                audio_source=arguments.get("audio_source", "pendant"),
            )
            # Return base64 encoded audio data
            result = {
                "audio_data_base64": base64.b64encode(audio_data).decode("utf-8"),
                "format": "ogg",
                "codec": "opus",
                "size_bytes": len(audio_data),
            }
        else:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": f"Unknown tool: {name}"}, indent=2),
                )
            ]

        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    except httpx.HTTPStatusError as e:
        error_response = {
            "error": f"HTTP {e.response.status_code}",
            "message": e.response.text,
        }
        return [TextContent(type="text", text=json.dumps(error_response, indent=2))]
    except Exception as e:
        error_response = {"error": str(e)}
        return [TextContent(type="text", text=json.dumps(error_response, indent=2))]
    finally:
        await client.close()


async def main():
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

