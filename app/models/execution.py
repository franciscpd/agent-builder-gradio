"""Execution log model for tracking workflow executions."""

import uuid
from datetime import datetime
from typing import Any, Dict

from sqlalchemy import JSON, Column, DateTime, Enum, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class ExecutionLog(Base):
    """Execution log model for tracking workflow and agent executions."""

    __tablename__ = "execution_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # What was executed
    execution_type = Column(
        Enum("agent", "workflow", name="execution_type_enum"),
        nullable=False,
    )
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    workflow_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workflows.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    conversation_id = Column(
        UUID(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    
    # Execution details
    status = Column(
        Enum("pending", "running", "success", "failed", "cancelled", name="execution_status_enum"),
        nullable=False,
        default="pending",
    )
    input_data = Column(JSON, default=dict)
    output_data = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)
    
    # Performance metrics
    execution_time = Column(Float, nullable=True)  # in seconds
    tokens_used = Column(JSON, default=dict)  # {prompt: X, completion: Y, total: Z}
    
    # Metadata
    execution_metadata = Column(JSON, default=dict)
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    workflow = relationship("Workflow", back_populates="execution_logs")

    def to_dict(self) -> Dict[str, Any]:
        """Convert execution log to dictionary."""
        return {
            "id": str(self.id),
            "execution_type": self.execution_type,
            "agent_id": str(self.agent_id) if self.agent_id else None,
            "workflow_id": str(self.workflow_id) if self.workflow_id else None,
            "conversation_id": str(self.conversation_id) if self.conversation_id else None,
            "status": self.status,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "error_message": self.error_message,
            "execution_time": self.execution_time,
            "tokens_used": self.tokens_used,
            "execution_metadata": self.execution_metadata,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }

