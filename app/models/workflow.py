"""Workflow model for storing workflow configurations."""

import uuid
from datetime import datetime
from typing import Any, Dict

from sqlalchemy import JSON, Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Workflow(Base):
    """Workflow configuration model."""

    __tablename__ = "workflows"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)

    # Workflow definition (nodes, edges, etc.)
    nodes = Column(JSON, default=list, nullable=False)  # List of node definitions
    edges = Column(JSON, default=list, nullable=False)  # List of connections
    config = Column(JSON, default=dict)  # Additional workflow configuration

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(String(10), default="true")

    # Relationships
    execution_logs = relationship(
        "ExecutionLog",
        back_populates="workflow",
        cascade="all, delete-orphan",
    )
    metrics = relationship("Metric", back_populates="workflow", cascade="all, delete-orphan")

    def to_dict(self) -> Dict[str, Any]:
        """Convert workflow to dictionary."""
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "nodes": self.nodes,
            "edges": self.edges,
            "config": self.config,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_active": self.is_active,
        }

