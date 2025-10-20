"""Agent schemas."""

from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class AgentCreate(BaseModel):
    """Schema for creating an agent."""

    name: str = Field(..., description="Agent name")
    description: Optional[str] = Field(None, description="Agent description")
    llm_provider: str = Field(..., description="LLM provider (openai, anthropic, gemini)")
    llm_model: str = Field(..., description="LLM model identifier")
    temperature: float = Field(0.7, description="Sampling temperature")
    max_tokens: int = Field(2000, description="Maximum tokens to generate")
    system_prompt: str = Field(..., description="System prompt")
    user_prompt_template: Optional[str] = Field(None, description="User prompt template")
    tools: List[str] = Field(default_factory=list, description="List of tool names")
    mcp_servers: List[Dict[str, Any]] = Field(
        default_factory=list, description="MCP server configurations"
    )
    config: Dict[str, Any] = Field(default_factory=dict, description="Additional configuration")


class AgentUpdate(BaseModel):
    """Schema for updating an agent."""

    name: Optional[str] = None
    description: Optional[str] = None
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    system_prompt: Optional[str] = None
    user_prompt_template: Optional[str] = None
    tools: Optional[List[str]] = None
    mcp_servers: Optional[List[Dict[str, Any]]] = None
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[str] = None


class AgentResponse(BaseModel):
    """Schema for agent response."""

    id: str
    name: str
    description: Optional[str]
    llm_provider: str
    llm_model: str
    temperature: float
    max_tokens: int
    system_prompt: str
    user_prompt_template: Optional[str]
    tools: List[str]
    mcp_servers: List[Dict[str, Any]]
    config: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    is_active: str


class AgentExecuteRequest(BaseModel):
    """Schema for agent execution request."""

    conversation_id: str = Field(..., description="Conversation ID")
    message: str = Field(..., description="User message")
    stream: bool = Field(False, description="Whether to stream response")


class AgentExecuteResponse(BaseModel):
    """Schema for agent execution response."""

    response: str
    usage: Dict[str, int]
    iterations: int
    error: Optional[str] = None

