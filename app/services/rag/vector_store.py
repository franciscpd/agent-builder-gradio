"""Vector store for managing embeddings in PostgreSQL with pgvector."""

from typing import List, Dict, Any, Optional
import uuid
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models.knowledge import DocumentChunk, Knowledge
from app.services.rag.embedding import EmbeddingService


class VectorStore:
    """Vector store for managing document embeddings."""

    def __init__(self, db: Session, embedding_service: EmbeddingService):
        """Initialize vector store.

        Args:
            db: Database session
            embedding_service: Embedding service instance
        """
        self.db = db
        self.embedding_service = embedding_service

    def add_document(
        self,
        title: str,
        content: str,
        chunks: List[str],
        source: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Add a document with its chunks to the vector store.

        Args:
            title: Document title
            content: Full document content
            chunks: List of text chunks
            source: Document source
            metadata: Additional metadata

        Returns:
            Document ID
        """
        # Create knowledge document
        doc = Knowledge(
            title=title,
            content=content,
            source=source,
            metadata=str(metadata or {}),
        )
        self.db.add(doc)
        self.db.flush()

        # Generate embeddings for chunks
        embeddings = self.embedding_service.embed_batch(chunks)

        # Create document chunks with embeddings
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_obj = DocumentChunk(
                document_id=doc.id,
                content=chunk,
                chunk_index=idx,
                embedding=embedding,
                metadata=str(metadata or {}),
            )
            self.db.add(chunk_obj)

        self.db.commit()
        return str(doc.id)

    def search(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.0,
        knowledge_base_ids: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Search for similar chunks using vector similarity with HNSW index.

        Args:
            query: Search query
            top_k: Number of results to return
            threshold: Minimum similarity threshold
            knowledge_base_ids: Optional list of knowledge base IDs to filter by

        Returns:
            List of matching chunks with metadata and scores
        """
        # Configure HNSW ef_search parameter for this session
        from app.core.config import settings
        self.db.execute(text(f"SET hnsw.ef_search = {settings.hnsw_ef_search}"))
        
        # Generate query embedding
        query_embedding = self.embedding_service.embed_text(query)

        # Build WHERE clause with optional knowledge base filter
        where_clauses = ["(dc.embedding <=> :query_embedding::vector) < :threshold"]
        params = {
            "query_embedding": str(query_embedding),
            "threshold": 1 - threshold,  # Convert similarity to distance
            "top_k": top_k,
        }
        
        if knowledge_base_ids:
            # Convert string IDs to UUID format for SQL
            where_clauses.append("dc.document_id = ANY(:knowledge_base_ids)")
            params["knowledge_base_ids"] = knowledge_base_ids
        
        where_clause = " AND ".join(where_clauses)

        # Perform similarity search using pgvector
        # Using cosine distance: <=>
        sql = text(f"""
            SELECT 
                dc.id,
                dc.document_id,
                dc.content,
                dc.chunk_index,
                dc.metadata,
                k.title,
                k.source,
                (dc.embedding <=> :query_embedding::vector) as distance,
                1 - (dc.embedding <=> :query_embedding::vector) as similarity
            FROM document_chunks dc
            JOIN knowledge k ON dc.document_id = k.id
            WHERE {where_clause}
            ORDER BY distance ASC
            LIMIT :top_k
        """)

        result = self.db.execute(sql, params)

        # Format results
        results = []
        for row in result:
            results.append({
                "chunk_id": str(row.id),
                "document_id": str(row.document_id),
                "content": row.content,
                "chunk_index": row.chunk_index,
                "document_title": row.title,
                "source": row.source,
                "distance": float(row.distance),
                "similarity": float(row.similarity),
                "metadata": row.metadata,
            })

        return results

    def delete_document(self, document_id: str) -> bool:
        """Delete a document and its chunks.

        Args:
            document_id: Document UUID

        Returns:
            True if successful
        """
        doc = self.db.query(Knowledge).filter(Knowledge.id == uuid.UUID(document_id)).first()
        if doc:
            self.db.delete(doc)
            self.db.commit()
            return True
        return False

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get a document by ID.

        Args:
            document_id: Document UUID

        Returns:
            Document dict or None
        """
        doc = self.db.query(Knowledge).filter(Knowledge.id == uuid.UUID(document_id)).first()
        if doc:
            return doc.to_dict()
        return None

    def list_documents(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """List all documents.

        Args:
            limit: Maximum number of documents to return
            offset: Number of documents to skip

        Returns:
            List of document dicts
        """
        docs = (
            self.db.query(Knowledge)
            .order_by(Knowledge.created_at.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )
        return [doc.to_dict() for doc in docs]

