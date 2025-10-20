"""RAG retriever for semantic search and context retrieval."""

from typing import List, Dict, Any, Optional

from app.services.rag.vector_store import VectorStore


class RAGRetriever:
    """RAG retriever for retrieving relevant context."""

    def __init__(self, vector_store: VectorStore, top_k: int = 5):
        """Initialize RAG retriever.

        Args:
            vector_store: Vector store instance
            top_k: Default number of results to retrieve
        """
        self.vector_store = vector_store
        self.top_k = top_k

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        threshold: float = 0.7,
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant chunks for a query.

        Args:
            query: Search query
            top_k: Number of results to return (overrides default)
            threshold: Minimum similarity threshold

        Returns:
            List of relevant chunks with metadata
        """
        k = top_k or self.top_k
        results = self.vector_store.search(query, top_k=k, threshold=threshold)
        return results

    def get_context(
        self,
        query: str,
        top_k: Optional[int] = None,
        threshold: float = 0.7,
    ) -> str:
        """Get formatted context string for a query.

        Args:
            query: Search query
            top_k: Number of results to retrieve
            threshold: Minimum similarity threshold

        Returns:
            Formatted context string
        """
        results = self.retrieve(query, top_k=top_k, threshold=threshold)
        
        if not results:
            return "No relevant context found."

        # Format context
        context_parts = []
        for idx, result in enumerate(results, 1):
            context_parts.append(
                f"[{idx}] Source: {result['document_title']}\n"
                f"{result['content']}\n"
            )

        return "\n---\n".join(context_parts)

    def rerank(
        self,
        query: str,
        results: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Rerank results (placeholder for future implementation).

        Args:
            query: Original query
            results: List of retrieval results

        Returns:
            Reranked results
        """
        # For now, just return results as-is
        # In future, could implement cross-encoder reranking
        return results

