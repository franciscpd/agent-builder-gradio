"""RAG search tool for knowledge base queries."""

from typing import Any, Dict

from app.services.agents.tools.base import Tool
from app.services.rag.retriever import RAGRetriever


class RAGSearchTool(Tool):
    """Tool for searching the knowledge base."""

    def __init__(self, retriever: RAGRetriever):
        """Initialize RAG search tool.

        Args:
            retriever: RAG retriever instance
        """
        self.retriever = retriever

    @property
    def name(self) -> str:
        """Tool name."""
        return "search_knowledge_base"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "Search the knowledge base for relevant information. "
            "Use this when you need to find specific information from documents."
        )

    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for LLM function calling."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query",
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Number of results to return (default: 5)",
                            "default": 5,
                        },
                    },
                    "required": ["query"],
                },
            },
        }

    async def execute(self, query: str, top_k: int = 5, **kwargs: Any) -> str:
        """Execute knowledge base search.

        Args:
            query: Search query
            top_k: Number of results to return
            **kwargs: Additional arguments

        Returns:
            Formatted search results
        """
        results = self.retriever.retrieve(query, top_k=top_k)
        
        if not results:
            return "No relevant information found in the knowledge base."

        # Format results
        output = f"Found {len(results)} relevant results:\n\n"
        for idx, result in enumerate(results, 1):
            output += f"[{idx}] {result['document_title']}\n"
            output += f"   {result['content'][:200]}...\n"
            output += f"   (Similarity: {result['similarity']:.2f})\n\n"

        return output

