"""Node executors for different node types."""

from typing import Any, Dict
from abc import ABC, abstractmethod


class BaseNode(ABC):
    """Base class for workflow nodes."""

    @abstractmethod
    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute the node.

        Args:
            state: Current workflow state
            **params: Node parameters

        Returns:
            Updated state
        """
        pass


class AgentNode(BaseNode):
    """Node that executes an agent."""

    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute agent node."""
        agent_id = params.get("agent_id")
        input_key = params.get("input_key", "input")
        output_key = params.get("output_key", "output")

        # Get input from state
        user_message = state.get(input_key, "")

        # Add agent_id to state so RAG nodes can access it
        if agent_id:
            state["agent_id"] = agent_id

        # Execute agent (would need agent executor here)
        # For now, placeholder
        result = f"Agent {agent_id} processed: {user_message}"

        # Update state
        state[output_key] = result
        return state


class ConditionNode(BaseNode):
    """Node for conditional branching."""

    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute condition node."""
        condition_key = params.get("condition_key")
        condition_value = params.get("condition_value")
        
        # Evaluate condition
        actual_value = state.get(condition_key)
        result = actual_value == condition_value

        # Store result
        state["_condition_result"] = result
        return state


class LoopNode(BaseNode):
    """Node for iteration."""

    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute loop node."""
        items_key = params.get("items_key")
        items = state.get(items_key, [])

        # Store loop state
        state["_loop_items"] = items
        state["_loop_index"] = 0
        return state


class RAGNode(BaseNode):
    """Node for RAG search."""

    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute RAG node."""
        from app.core.database import SessionLocal
        from app.services.rag.vector_store import VectorStore
        from app.services.rag.embedding import EmbeddingService
        from app.models.agent import Agent
        
        query = params.get("query", "") or state.get("input", "")
        top_k = params.get("top_k", 5)
        output_key = params.get("output_key", "context")

        if not query:
            state[output_key] = ""
            return state

        try:
            with SessionLocal() as db:
                # Get agent's knowledge bases if agent_id is in state
                knowledge_base_ids = None
                agent_id = state.get("agent_id")
                
                if agent_id:
                    agent = db.query(Agent).filter(Agent.id == agent_id).first()
                    if agent and agent.knowledge_bases:
                        knowledge_base_ids = [str(kb.id) for kb in agent.knowledge_bases]
                
                # Perform RAG search
                embedding_service = EmbeddingService()
                vector_store = VectorStore(db, embedding_service)
                
                results = vector_store.search(
                    query=query,
                    top_k=top_k,
                    threshold=0.0,
                    knowledge_base_ids=knowledge_base_ids
                )
                
                # Format context from results
                if results:
                    context_parts = []
                    for i, result in enumerate(results, 1):
                        context_parts.append(
                            f"[{i}] {result['document_title']}\n{result['content']}\n"
                        )
                    context = "\n".join(context_parts)
                else:
                    context = "No relevant information found."
                
                state[output_key] = context
                state["rag_results"] = results
                
        except Exception as e:
            state[output_key] = f"Error performing RAG search: {str(e)}"
            state["rag_results"] = []
        
        return state


class ToolNode(BaseNode):
    """Node for executing a tool."""

    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute tool node."""
        tool_name = params.get("tool_name")
        input_key = params.get("input_key", "input")
        output_key = params.get("output_key", "output")

        tool_input = state.get(input_key, "")

        # Placeholder for tool execution
        result = f"Tool {tool_name} result for: {tool_input}"

        state[output_key] = result
        return state


class InputNode(BaseNode):
    """Node for workflow input."""

    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute input node."""
        # Input node just sets the initial state
        input_value = params.get("value", "")
        output_key = params.get("output_key", "input")
        
        state[output_key] = input_value
        return state


class OutputNode(BaseNode):
    """Node for workflow output."""

    async def execute(self, state: Dict[str, Any], **params: Any) -> Dict[str, Any]:
        """Execute output node."""
        input_key = params.get("input_key", "output")
        
        # Get output value from state
        output_value = state.get(input_key, "")
        state["_workflow_output"] = output_value
        return state


class NodeExecutor:
    """Executor for different node types."""

    def __init__(self):
        """Initialize node executor."""
        self.node_types = {
            "agent": AgentNode(),
            "condition": ConditionNode(),
            "loop": LoopNode(),
            "rag": RAGNode(),
            "tool": ToolNode(),
            "input": InputNode(),
            "output": OutputNode(),
        }

    async def execute_node(
        self,
        node_type: str,
        state: Dict[str, Any],
        **params: Any,
    ) -> Dict[str, Any]:
        """Execute a node.

        Args:
            node_type: Type of node to execute
            state: Current workflow state
            **params: Node parameters

        Returns:
            Updated state
        """
        node = self.node_types.get(node_type)
        if not node:
            raise ValueError(f"Unknown node type: {node_type}")

        return await node.execute(state, **params)

