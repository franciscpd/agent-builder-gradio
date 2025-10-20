"""Knowledge base models for RAG system."""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from app.core.database import Base


class Knowledge(Base):
    """Knowledge document model."""

    __tablename__ = "knowledge"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False, index=True)
    source = Column(String(500), nullable=True)  # URL, file path, etc.
    content = Column(Text, nullable=False)
    content_type = Column(String(50), default="text")  # text, pdf, markdown, etc.
    
    # Metadata
    knowledge_metadata = Column(String, default="{}")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    chunks = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan",
    )

    def to_dict(self) -> Dict[str, Any]:
        """Convert knowledge document to dictionary."""
        return {
            "id": str(self.id),
            "title": self.title,
            "source": self.source,
            "content": self.content[:500] + "..." if len(self.content) > 500 else self.content,
            "content_type": self.content_type,
            "knowledge_metadata": self.knowledge_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "chunk_count": len(self.chunks) if self.chunks else 0,
        }


class DocumentChunk(Base):
    """Document chunk model with embeddings for RAG."""

    __tablename__ = "document_chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(
        UUID(as_uuid=True),
        ForeignKey("knowledge.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Chunk content and metadata
    content = Column(Text, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    
    # Embedding vector (1536 dimensions for OpenAI text-embedding-3-small)
    embedding = Column(Vector(1536))
    
    # Metadata
    knowledge_metadata = Column(String, default="{}")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    document = relationship("Knowledge", back_populates="chunks")

    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary."""
        return {
            "id": str(self.id),
            "document_id": str(self.document_id),
            "content": self.content[:200] + "..." if len(self.content) > 200 else self.content,
            "chunk_index": self.chunk_index,
            "knowledge_metadata": self.knowledge_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

