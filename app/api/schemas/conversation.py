"""Conversation schemas."""

from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    """Schema for creating a message."""

    role: str = Field(..., description="Message role (user, assistant, system)")
    content: str = Field(..., description="Message content")
    agent_id: Optional[str] = Field(None, description="Associated agent ID")


class MessageResponse(BaseModel):
    """Schema for message response."""

    id: str
    conversation_id: str
    agent_id: Optional[str]
    role: str
    content: str
    tool_calls: Optional[List[Dict[str, Any]]]
    metadata: Dict[str, Any]
    created_at: datetime


class ConversationCreate(BaseModel):
    """Schema for creating a conversation."""

    title: Optional[str] = Field(None, description="Conversation title")
    agent_id: Optional[str] = Field(None, description="Associated agent ID")
    workflow_id: Optional[str] = Field(None, description="Associated workflow ID")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class ConversationResponse(BaseModel):
    """Schema for conversation response."""

    id: str
    title: Optional[str]
    agent_id: Optional[str]
    workflow_id: Optional[str]
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    message_count: int

