"""Limitless API client."""

import os
from typing import Any, Optional

import httpx


class LimitlessClient:
    """Client for Limitless API."""

    BASE_URL = "https://api.limitless.ai"

    def __init__(self, api_key: str):
        """Initialize the client with API key."""
        self.api_key = api_key
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers={"X-API-Key": api_key},
            timeout=30.0,
        )

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def get_lifelogs(
        self,
        timezone: Optional[str] = None,
        date: Optional[str] = None,
        start: Optional[str] = None,
        end: Optional[str] = None,
        cursor: Optional[str] = None,
        direction: str = "desc",
        include_markdown: bool = True,
        include_headings: bool = True,
        is_starred: Optional[bool] = None,
        limit: Optional[int] = None,
        include_contents: bool = True,
        search: Optional[str] = None,
    ) -> dict[str, Any]:
        """Get list of lifelogs."""
        params: dict[str, Any] = {}
        if timezone:
            params["timezone"] = timezone
        if date:
            params["date"] = date
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        if cursor:
            params["cursor"] = cursor
        if direction:
            params["direction"] = direction
        if include_markdown is not None:
            params["includeMarkdown"] = include_markdown
        if include_headings is not None:
            params["includeHeadings"] = include_headings
        if is_starred is not None:
            params["isStarred"] = is_starred
        if limit:
            params["limit"] = limit
        if include_contents is not None:
            params["includeContents"] = include_contents
        if search:
            params["search"] = search

        response = await self.client.get("/v1/lifelogs", params=params)
        response.raise_for_status()
        return response.json()

    async def get_lifelog(
        self,
        lifelog_id: str,
        timezone: Optional[str] = None,
        include_markdown: bool = True,
        include_headings: bool = True,
        include_contents: bool = True,
    ) -> dict[str, Any]:
        """Get a single lifelog by ID."""
        params: dict[str, Any] = {}
        if timezone:
            params["timezone"] = timezone
        if include_markdown is not None:
            params["includeMarkdown"] = include_markdown
        if include_headings is not None:
            params["includeHeadings"] = include_headings
        if include_contents is not None:
            params["includeContents"] = include_contents

        response = await self.client.get(f"/v1/lifelogs/{lifelog_id}", params=params)
        response.raise_for_status()
        return response.json()

    async def delete_lifelog(self, lifelog_id: str) -> dict[str, Any]:
        """Delete a lifelog by ID."""
        response = await self.client.delete(f"/v1/lifelogs/{lifelog_id}")
        response.raise_for_status()
        return response.json()

    async def get_chats(
        self,
        cursor: Optional[str] = None,
        direction: str = "desc",
        limit: Optional[int] = None,
        timezone: Optional[str] = None,
        is_scheduled: Optional[bool] = None,
        global_prompt_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """Get list of chats."""
        params: dict[str, Any] = {}
        if cursor:
            params["cursor"] = cursor
        if direction:
            params["direction"] = direction
        if limit:
            params["limit"] = limit
        if timezone:
            params["timezone"] = timezone
        if is_scheduled is not None:
            params["isScheduled"] = is_scheduled
        if global_prompt_id:
            params["globalPromptId"] = global_prompt_id

        response = await self.client.get("/v1/chats", params=params)
        response.raise_for_status()
        return response.json()

    async def get_chat(
        self,
        chat_id: str,
        timezone: Optional[str] = None,
    ) -> dict[str, Any]:
        """Get a single chat by ID."""
        params: dict[str, Any] = {}
        if timezone:
            params["timezone"] = timezone

        response = await self.client.get(f"/v1/chats/{chat_id}", params=params)
        response.raise_for_status()
        return response.json()

    async def delete_chat(self, chat_id: str) -> dict[str, Any]:
        """Delete a chat by ID."""
        response = await self.client.delete(f"/v1/chats/{chat_id}")
        response.raise_for_status()
        return response.json()

    async def download_audio(
        self,
        start_ms: int,
        end_ms: int,
        audio_source: str = "pendant",
    ) -> bytes:
        """Download audio for a specified time range."""
        params = {
            "audioSource": audio_source,
            "startMs": start_ms,
            "endMs": end_ms,
        }
        response = await self.client.get("/v1/download-audio", params=params)
        response.raise_for_status()
        return response.content

