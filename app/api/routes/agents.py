"""Agent API routes."""

from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.api.schemas.agent import (
    AgentCreate,
    AgentUpdate,
    AgentResponse,
    AgentExecuteRequest,
    AgentExecuteResponse,
)
from app.models.agent import Agent
from app.services.agents.agent import AgentExecutor
from app.services.agents.conversation_manager import ConversationManager
from app.services.agents.tool_manager import ToolManager

router = APIRouter()


@router.post("/", response_model=AgentResponse)
def create_agent(
    data: AgentCreate,
    db: Session = Depends(get_db),
):
    """Create a new agent."""
    agent = Agent(
        name=data.name,
        description=data.description,
        llm_provider=data.llm_provider,
        llm_model=data.llm_model,
        temperature=data.temperature,
        max_tokens=data.max_tokens,
        system_prompt=data.system_prompt,
        user_prompt_template=data.user_prompt_template,
        tools=data.tools,
        mcp_servers=data.mcp_servers,
        config=data.config,
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent.to_dict()


@router.get("/", response_model=List[AgentResponse])
def list_agents(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """List all agents."""
    agents = db.query(Agent).order_by(Agent.created_at.desc()).limit(limit).offset(offset).all()
    return [agent.to_dict() for agent in agents]


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent(
    agent_id: str,
    db: Session = Depends(get_db),
):
    """Get agent details."""
    agent = db.query(Agent).filter(Agent.id == uuid.UUID(agent_id)).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent.to_dict()


@router.put("/{agent_id}", response_model=AgentResponse)
def update_agent(
    agent_id: str,
    data: AgentUpdate,
    db: Session = Depends(get_db),
):
    """Update an agent."""
    agent = db.query(Agent).filter(Agent.id == uuid.UUID(agent_id)).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Update fields
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)

    db.commit()
    db.refresh(agent)
    return agent.to_dict()


@router.delete("/{agent_id}")
def delete_agent(
    agent_id: str,
    db: Session = Depends(get_db),
):
    """Delete an agent."""
    agent = db.query(Agent).filter(Agent.id == uuid.UUID(agent_id)).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    db.delete(agent)
    db.commit()
    return {"message": "Agent deleted"}


@router.post("/{agent_id}/execute", response_model=AgentExecuteResponse)
async def execute_agent(
    agent_id: str,
    data: AgentExecuteRequest,
    db: Session = Depends(get_db),
):
    """Execute an agent."""
    tool_manager = ToolManager()
    conversation_manager = ConversationManager(db)
    executor = AgentExecutor(db, tool_manager, conversation_manager)

    try:
        result = await executor.execute(
            agent_id=agent_id,
            conversation_id=data.conversation_id,
            user_message=data.message,
            stream=data.stream,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

