"""Template model for pre-configured agents and workflows."""

import uuid
from datetime import datetime
from typing import Any, Dict

from sqlalchemy import JSON, Column, DateTime, Enum, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Template(Base):
    """Template model for pre-configured agents and workflows."""

    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Template type
    template_type = Column(
        Enum("agent", "workflow", name="template_type_enum"),
        nullable=False,
    )
    
    # Template configuration (agent or workflow definition)
    config = Column(JSON, nullable=False)
    
    # Category and tags
    category = Column(String(100), nullable=True, index=True)
    tags = Column(JSON, default=list)
    
    # Metadata
    is_public = Column(String(10), default="true")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert template to dictionary."""
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "template_type": self.template_type,
            "config": self.config,
            "category": self.category,
            "tags": self.tags,
            "is_public": self.is_public,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

