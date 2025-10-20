"""Conversation API routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.api.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse,
)
from app.services.agents.conversation_manager import ConversationManager

router = APIRouter()


@router.post("/", response_model=ConversationResponse)
def create_conversation(
    data: ConversationCreate,
    db: Session = Depends(get_db),
):
    """Create a new conversation."""
    manager = ConversationManager(db)
    conversation_id = manager.create_conversation(
        title=data.title,
        agent_id=data.agent_id,
        workflow_id=data.workflow_id,
        metadata=data.metadata,
    )
    conversation = manager.get_conversation(conversation_id)
    return conversation


@router.get("/", response_model=List[ConversationResponse])
def list_conversations(
    agent_id: str = None,
    workflow_id: str = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """List conversations."""
    manager = ConversationManager(db)
    conversations = manager.list_conversations(
        agent_id=agent_id,
        workflow_id=workflow_id,
        limit=limit,
        offset=offset,
    )
    return conversations


@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
):
    """Get conversation details."""
    manager = ConversationManager(db)
    conversation = manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
):
    """Delete a conversation."""
    manager = ConversationManager(db)
    success = manager.delete_conversation(conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"message": "Conversation deleted"}


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
def add_message(
    conversation_id: str,
    data: MessageCreate,
    db: Session = Depends(get_db),
):
    """Add a message to a conversation."""
    manager = ConversationManager(db)
    message_id = manager.add_message(
        conversation_id=conversation_id,
        role=data.role,
        content=data.content,
        agent_id=data.agent_id,
    )
    # Get the created message (simplified)
    messages = manager.get_messages(conversation_id, limit=1)
    if messages:
        return messages[-1]
    raise HTTPException(status_code=500, detail="Failed to create message")


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
def get_messages(
    conversation_id: str,
    limit: int = None,
    db: Session = Depends(get_db),
):
    """Get messages from a conversation."""
    manager = ConversationManager(db)
    messages = manager.get_messages(conversation_id, limit=limit)
    return messages

