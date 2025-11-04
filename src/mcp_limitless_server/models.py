"""Data models for Limitless API responses."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class ContentNode(BaseModel):
    """Content node in a lifelog entry."""

    type: str
    content: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    start_offset_ms: Optional[int] = None
    end_offset_ms: Optional[int] = None
    children: Optional[list["ContentNode"]] = None
    speaker_name: Optional[str] = None
    speaker_identifier: Optional[str] = None

    class Config:
        """Pydantic config."""

        populate_by_name = True
        fields = {
            "start_time": "startTime",
            "end_time": "endTime",
            "start_offset_ms": "startOffsetMs",
            "end_offset_ms": "endOffsetMs",
            "speaker_name": "speakerName",
            "speaker_identifier": "speakerIdentifier",
        }


class Lifelog(BaseModel):
    """Lifelog entry."""

    id: str
    title: str
    markdown: Optional[str] = None
    contents: list[ContentNode] = []
    start_time: datetime
    end_time: datetime
    is_starred: bool = False
    updated_at: datetime

    class Config:
        """Pydantic config."""

        populate_by_name = True
        fields = {
            "start_time": "startTime",
            "end_time": "endTime",
            "is_starred": "isStarred",
            "updated_at": "updatedAt",
        }


class LifelogsResponse(BaseModel):
    """Response for lifelogs list."""

    data: dict[str, Any]
    meta: dict[str, Any]


class LifelogResponse(BaseModel):
    """Response for single lifelog."""

    data: dict[str, Any]


class ChatMessage(BaseModel):
    """Chat message."""

    id: str
    text: Optional[str] = None
    tool_calls: Optional[list[dict[str, Any]]] = None
    tool_results: Optional[list[dict[str, Any]]] = None
    created_at: datetime
    user: dict[str, Any]

    class Config:
        """Pydantic config."""

        populate_by_name = True
        fields = {
            "tool_calls": "toolCalls",
            "tool_results": "toolResults",
            "created_at": "createdAt",
        }


class Chat(BaseModel):
    """Chat conversation."""

    id: str
    summary: Optional[str] = None
    created_at: datetime
    started_at: datetime
    messages: list[ChatMessage]
    visibility: str

    class Config:
        """Pydantic config."""

        populate_by_name = True
        fields = {
            "created_at": "createdAt",
            "started_at": "startedAt",
        }


class ChatsResponse(BaseModel):
    """Response for chats list."""

    data: dict[str, Any]
    meta: dict[str, Any]


class ChatResponse(BaseModel):
    """Response for single chat."""

    data: dict[str, Any]

