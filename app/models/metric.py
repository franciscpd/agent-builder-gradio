"""Metrics model for tracking performance and quality."""

import uuid
from datetime import datetime
from typing import Any, Dict

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Metric(Base):
    """Metric model for tracking performance and quality metrics."""

    __tablename__ = "metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # What is being measured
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
    execution_log_id = Column(
        UUID(as_uuid=True),
        ForeignKey("execution_logs.id", ondelete="CASCADE"),
        nullable=True,
    )
    
    # Metric type and value
    metric_type = Column(String(100), nullable=False, index=True)  # accuracy, latency, cost, etc.
    metric_name = Column(String(255), nullable=False)
    metric_value = Column(Float, nullable=False)
    
    # Additional data
    metric_metadata = Column(JSON, default=dict)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Relationships
    agent = relationship("Agent", back_populates="metrics")
    workflow = relationship("Workflow", back_populates="metrics")

    def to_dict(self) -> Dict[str, Any]:
        """Convert metric to dictionary."""
        return {
            "id": str(self.id),
            "agent_id": str(self.agent_id) if self.agent_id else None,
            "workflow_id": str(self.workflow_id) if self.workflow_id else None,
            "conversation_id": str(self.conversation_id) if self.conversation_id else None,
            "execution_log_id": str(self.execution_log_id) if self.execution_log_id else None,
            "metric_type": self.metric_type,
            "metric_name": self.metric_name,
            "metric_value": self.metric_value,
            "metric_metadata": self.metric_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

