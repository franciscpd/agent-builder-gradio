"""Tests for agent system."""

import pytest
import uuid
from app.models.agent import Agent
from app.services.agents.tool_manager import ToolManager
from app.services.agents.tools.metadata_tool import MetadataExtractorTool


def test_create_agent(db_session):
    """Test creating an agent."""
    agent = Agent(
        name="Test Agent",
        description="Test description",
        llm_provider="openai",
        llm_model="gpt-4o-mini",
        system_prompt="You are a test agent.",
        temperature=0.7,
        max_tokens=1000,
    )
    db_session.add(agent)
    db_session.commit()

    assert agent.id is not None
    assert agent.name == "Test Agent"


def test_agent_to_dict(db_session):
    """Test agent serialization."""
    agent = Agent(
        name="Test Agent",
        llm_provider="openai",
        llm_model="gpt-4o-mini",
        system_prompt="Test",
    )
    db_session.add(agent)
    db_session.commit()

    agent_dict = agent.to_dict()
    assert agent_dict["name"] == "Test Agent"
    assert agent_dict["llm_provider"] == "openai"


def test_tool_manager():
    """Test tool manager."""
    manager = ToolManager()
    tool = MetadataExtractorTool()
    
    manager.register_tool(tool)
    assert tool.name in manager.list_tools()
    
    retrieved_tool = manager.get_tool(tool.name)
    assert retrieved_tool is not None
    assert retrieved_tool.name == tool.name


@pytest.mark.asyncio
async def test_metadata_tool():
    """Test metadata extraction tool."""
    tool = MetadataExtractorTool()
    
    text = "Contact me at test@example.com or call 555-123-4567"
    result = await tool.execute(text=text)
    
    assert "test@example.com" in result
    assert "555-123-4567" in result

