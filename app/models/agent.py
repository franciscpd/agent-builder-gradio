"""Agent model for storing agent configurations."""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, Column, DateTime, Enum, Float, Integer, String, Table, Text, ForeignKey
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base

# Association table for many-to-many relationship between Agent and Knowledge
agent_knowledge = Table(
    'agent_knowledge',
    Base.metadata,
    Column('agent_id', UUID(as_uuid=True), ForeignKey('agents.id', ondelete='CASCADE'), primary_key=True),
    Column('knowledge_id', UUID(as_uuid=True), ForeignKey('knowledge.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', DateTime, nullable=False, server_default=sa_text('now()')),
)


class Agent(Base):
    """Agent configuration model."""

    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)

    # LLM Configuration
    llm_provider = Column(
        Enum("openai", "anthropic", "gemini", name="llm_provider_enum"),
        nullable=False,
        default="openai",
    )
    llm_model = Column(String(100), nullable=False)
    temperature = Column(Float, default=0.7)
    max_tokens = Column(Integer, default=2000)

    # Prompts
    system_prompt = Column(Text, nullable=False)
    user_prompt_template = Column(Text, nullable=True)

    # Tools and MCP
    tools = Column(JSON, default=list)  # List of tool names/configs
    mcp_servers = Column(JSON, default=list)  # MCP server configurations

    # Additional configuration
    config = Column(JSON, default=dict)  # Extra configuration

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(String(10), default="true")

    # Relationships
    messages = relationship("Message", back_populates="agent", cascade="all, delete-orphan")
    metrics = relationship("Metric", back_populates="agent", cascade="all, delete-orphan")
    knowledge_bases = relationship(
        "Knowledge",
        secondary=agent_knowledge,
        backref="agents"
    )

    def to_dict(self) -> Dict[str, Any]:
        """Convert agent to dictionary."""
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "llm_provider": self.llm_provider,
            "llm_model": self.llm_model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "system_prompt": self.system_prompt,
            "user_prompt_template": self.user_prompt_template,
            "tools": self.tools,
            "mcp_servers": self.mcp_servers,
            "config": self.config,
            "knowledge_base_ids": [str(kb.id) for kb in self.knowledge_bases] if self.knowledge_bases else [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_active": self.is_active,
        }

