"""Conversation manager for handling conversation history."""

from typing import List, Dict, Any, Optional
import uuid
from sqlalchemy.orm import Session

from app.models.conversation import Conversation, Message


class ConversationManager:
    """Manager for conversation history and persistence."""

    def __init__(self, db: Session):
        """Initialize conversation manager.

        Args:
            db: Database session
        """
        self.db = db

    def create_conversation(
        self,
        title: Optional[str] = None,
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Create a new conversation.

        Args:
            title: Conversation title
            agent_id: Associated agent ID
            workflow_id: Associated workflow ID
            metadata: Additional metadata

        Returns:
            Conversation ID
        """
        conversation = Conversation(
            title=title,
            agent_id=uuid.UUID(agent_id) if agent_id else None,
            workflow_id=uuid.UUID(workflow_id) if workflow_id else None,
            metadata=metadata or {},
        )
        self.db.add(conversation)
        self.db.commit()
        return str(conversation.id)

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        agent_id: Optional[str] = None,
        tool_calls: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Add a message to a conversation.

        Args:
            conversation_id: Conversation UUID
            role: Message role (user, assistant, system, tool)
            content: Message content
            agent_id: Agent ID if from an agent
            tool_calls: Tool calls made in this message
            metadata: Additional metadata

        Returns:
            Message ID
        """
        message = Message(
            conversation_id=uuid.UUID(conversation_id),
            agent_id=uuid.UUID(agent_id) if agent_id else None,
            role=role,
            content=content,
            tool_calls=tool_calls,
            metadata=metadata or {},
        )
        self.db.add(message)
        self.db.commit()
        return str(message.id)

    def get_messages(
        self,
        conversation_id: str,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Get messages from a conversation.

        Args:
            conversation_id: Conversation UUID
            limit: Maximum number of messages to return

        Returns:
            List of message dicts
        """
        query = (
            self.db.query(Message)
            .filter(Message.conversation_id == uuid.UUID(conversation_id))
            .order_by(Message.created_at.asc())
        )

        if limit:
            query = query.limit(limit)

        messages = query.all()
        return [msg.to_dict() for msg in messages]

    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Get conversation details.

        Args:
            conversation_id: Conversation UUID

        Returns:
            Conversation dict or None
        """
        conversation = (
            self.db.query(Conversation)
            .filter(Conversation.id == uuid.UUID(conversation_id))
            .first()
        )
        if conversation:
            return conversation.to_dict()
        return None

    def list_conversations(
        self,
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """List conversations.

        Args:
            agent_id: Filter by agent ID
            workflow_id: Filter by workflow ID
            limit: Maximum number to return
            offset: Number to skip

        Returns:
            List of conversation dicts
        """
        query = self.db.query(Conversation)

        if agent_id:
            query = query.filter(Conversation.agent_id == uuid.UUID(agent_id))
        if workflow_id:
            query = query.filter(Conversation.workflow_id == uuid.UUID(workflow_id))

        conversations = (
            query.order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )

        return [conv.to_dict() for conv in conversations]

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and its messages.

        Args:
            conversation_id: Conversation UUID

        Returns:
            True if successful
        """
        conversation = (
            self.db.query(Conversation)
            .filter(Conversation.id == uuid.UUID(conversation_id))
            .first()
        )
        if conversation:
            self.db.delete(conversation)
            self.db.commit()
            return True
        return False

    def format_for_llm(self, conversation_id: str) -> List[Dict[str, str]]:
        """Format conversation messages for LLM input.

        Args:
            conversation_id: Conversation UUID

        Returns:
            List of message dicts with 'role' and 'content'
        """
        messages = self.get_messages(conversation_id)
        
        # Format for LLM (only keep role and content)
        formatted = []
        for msg in messages:
            if msg["role"] in ["user", "assistant", "system"]:
                formatted.append({
                    "role": msg["role"],
                    "content": msg["content"],
                })

        return formatted

