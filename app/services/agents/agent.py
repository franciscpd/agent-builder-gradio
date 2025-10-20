"""Agent executor for running agents with LLMs and tools."""

from typing import Any, AsyncIterator, Dict, List, Optional
import uuid
from sqlalchemy.orm import Session

from app.models.agent import Agent as AgentModel
from app.services.llm.factory import get_llm_provider
from app.services.agents.tool_manager import ToolManager
from app.services.agents.conversation_manager import ConversationManager


class AgentExecutor:
    """Executor for running agents."""

    def __init__(
        self,
        db: Session,
        tool_manager: ToolManager,
        conversation_manager: ConversationManager,
    ):
        """Initialize agent executor.

        Args:
            db: Database session
            tool_manager: Tool manager instance
            conversation_manager: Conversation manager instance
        """
        self.db = db
        self.tool_manager = tool_manager
        self.conversation_manager = conversation_manager

    def _load_agent(self, agent_id: str) -> AgentModel:
        """Load agent from database.

        Args:
            agent_id: Agent UUID

        Returns:
            Agent model instance

        Raises:
            ValueError: If agent not found
        """
        agent = self.db.query(AgentModel).filter(AgentModel.id == uuid.UUID(agent_id)).first()
        if not agent:
            raise ValueError(f"Agent not found: {agent_id}")
        return agent

    async def execute(
        self,
        agent_id: str,
        conversation_id: str,
        user_message: str,
        stream: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Execute an agent with a user message.

        Args:
            agent_id: Agent UUID
            conversation_id: Conversation UUID
            user_message: User's message
            stream: Whether to stream the response
            **kwargs: Additional parameters

        Returns:
            Execution result with response and metadata
        """
        # Load agent configuration
        agent = self._load_agent(agent_id)

        # Add user message to conversation
        self.conversation_manager.add_message(
            conversation_id=conversation_id,
            role="user",
            content=user_message,
        )

        # Get conversation history
        messages = self.conversation_manager.format_for_llm(conversation_id)

        # Get LLM provider
        llm = get_llm_provider(
            provider=agent.llm_provider,
            model=agent.llm_model,
            temperature=agent.temperature,
            max_tokens=agent.max_tokens,
        )

        # Get tool schemas if agent has tools
        tool_schemas = None
        if agent.tools:
            tool_schemas = self.tool_manager.get_tool_schemas(agent.tools)

        # Generate response
        if stream:
            return await self._execute_stream(
                agent=agent,
                conversation_id=conversation_id,
                messages=messages,
                llm=llm,
                tool_schemas=tool_schemas,
            )
        else:
            return await self._execute_sync(
                agent=agent,
                conversation_id=conversation_id,
                messages=messages,
                llm=llm,
                tool_schemas=tool_schemas,
            )

    async def _execute_sync(
        self,
        agent: AgentModel,
        conversation_id: str,
        messages: List[Dict[str, str]],
        llm: Any,
        tool_schemas: Optional[List[Dict[str, Any]]],
    ) -> Dict[str, Any]:
        """Execute agent synchronously.

        Args:
            agent: Agent model
            conversation_id: Conversation UUID
            messages: Message history
            llm: LLM provider instance
            tool_schemas: Tool schemas

        Returns:
            Execution result
        """
        max_iterations = 10
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            # Generate response
            response = await llm.generate(
                messages=messages,
                system_prompt=agent.system_prompt,
                tools=tool_schemas,
            )

            # Check if tool calls are needed
            if response.get("tool_calls"):
                # Execute tool calls
                for tool_call in response["tool_calls"]:
                    tool_result = await self.tool_manager.execute_tool_call(tool_call)
                    
                    # Add tool result to messages
                    messages.append({
                        "role": "assistant",
                        "content": response["content"] or "",
                    })
                    messages.append({
                        "role": "tool",
                        "content": tool_result,
                    })

                # Continue the loop to get next response
                continue
            else:
                # No more tool calls, save response and return
                self.conversation_manager.add_message(
                    conversation_id=conversation_id,
                    role="assistant",
                    content=response["content"],
                    agent_id=str(agent.id),
                    metadata={"usage": response.get("usage", {})},
                )

                return {
                    "response": response["content"],
                    "usage": response.get("usage", {}),
                    "iterations": iteration,
                }

        # Max iterations reached
        return {
            "response": "Maximum iterations reached.",
            "usage": {},
            "iterations": iteration,
            "error": "max_iterations_reached",
        }

    async def _execute_stream(
        self,
        agent: AgentModel,
        conversation_id: str,
        messages: List[Dict[str, str]],
        llm: Any,
        tool_schemas: Optional[List[Dict[str, Any]]],
    ) -> AsyncIterator[str]:
        """Execute agent with streaming response.

        Args:
            agent: Agent model
            conversation_id: Conversation UUID
            messages: Message history
            llm: LLM provider instance
            tool_schemas: Tool schemas

        Yields:
            Response chunks
        """
        # For streaming, we don't support tool calls yet (simplified)
        full_response = ""
        
        async for chunk in llm.generate_stream(
            messages=messages,
            system_prompt=agent.system_prompt,
        ):
            full_response += chunk
            yield chunk

        # Save complete response
        self.conversation_manager.add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=full_response,
            agent_id=str(agent.id),
        )

