"""Agents tab for managing agents."""

import gradio as gr
from typing import Dict, List, Any
from app.core.database import SessionLocal
from app.models.agent import Agent
from app.models.knowledge import Knowledge


def create_agents_tab():
    """Create the agents management tab."""
    gr.Markdown("## Agent Management")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### Existing Agents")
            agents_list = gr.Dropdown(
                label="Agents",
                choices=["No agents yet"],
                value=None,
            )
            
            with gr.Row():
                load_btn = gr.Button("Load", scale=1)
                delete_btn = gr.Button("Delete", scale=1, variant="stop")
            
        with gr.Column(scale=2):
            gr.Markdown("### Agent Configuration")
            
            agent_name = gr.Textbox(label="Name", placeholder="My Agent")
            agent_desc = gr.Textbox(
                label="Description",
                placeholder="Agent description...",
                lines=2,
            )
            
            with gr.Row():
                llm_provider = gr.Dropdown(
                    label="LLM Provider",
                    choices=["openai", "anthropic", "gemini"],
                    value="openai",
                )
                
                llm_model = gr.Dropdown(
                    label="Model",
                    choices=["gpt-4o-mini", "gpt-4", "claude-3-5-sonnet-20241022", "gemini-1.5-flash"],
                    value="gpt-4o-mini",
                )
            
            system_prompt = gr.Textbox(
                label="System Prompt",
                placeholder="You are a helpful assistant...",
                lines=5,
            )
            
            with gr.Row():
                temperature = gr.Slider(
                    label="Temperature",
                    minimum=0.0,
                    maximum=2.0,
                    value=0.7,
                    step=0.1,
                )
                
                max_tokens = gr.Slider(
                    label="Max Tokens",
                    minimum=100,
                    maximum=4000,
                    value=2000,
                    step=100,
                )
            
            tools_checklist = gr.CheckboxGroup(
                label="Tools",
                choices=[
                    "search_knowledge_base",
                    "extract_metadata",
                    "web_search",
                    "calculator",
                ],
                value=[],
            )
            
            # Knowledge Bases selection
            gr.Markdown("### 📚 Knowledge Bases")
            gr.Markdown("*Select which knowledge bases this agent can access*")
            
            knowledge_bases_select = gr.CheckboxGroup(
                label="Available Knowledge Bases",
                choices=[],
                value=[],
                info="Agent will only search in selected knowledge bases during RAG operations"
            )
            
            refresh_kb_btn = gr.Button("🔄 Refresh Knowledge Bases", size="sm")
            
            with gr.Row():
                save_btn = gr.Button("💾 Save Agent", variant="primary")
                test_btn = gr.Button("🧪 Test Agent")
            
            status = gr.Textbox(label="Status", interactive=False)

    # Helper functions
    def load_knowledge_bases():
        """Load all knowledge bases from database."""
        try:
            with SessionLocal() as db:
                kbs = db.query(Knowledge).all()
                if not kbs:
                    return []
                return [(f"{kb.title} ({kb.content_type})", str(kb.id)) for kb in kbs]
        except Exception as e:
            print(f"Error loading knowledge bases: {e}")
            return []
    
    def load_agents():
        """Load all agents from database."""
        try:
            with SessionLocal() as db:
                agents = db.query(Agent).filter(Agent.is_active == "true").all()
                if not agents:
                    return ["No agents yet"]
                return [f"{agent.name} ({agent.id})" for agent in agents]
        except Exception as e:
            print(f"Error loading agents: {e}")
            return ["Error loading agents"]
    
    # Event handlers
    def refresh_knowledge_bases():
        """Refresh knowledge bases list."""
        kb_list = load_knowledge_bases()
        return gr.update(choices=kb_list)
    
    def save_agent(
        name, desc, provider, model, sys_prompt, 
        temp, max_tok, tools, kb_ids
    ):
        """Save agent to database."""
        if not name or not sys_prompt:
            return "❌ Name and System Prompt are required!"
        
        try:
            with SessionLocal() as db:
                # Create new agent
                agent = Agent(
                    name=name,
                    description=desc,
                    llm_provider=provider,
                    llm_model=model,
                    system_prompt=sys_prompt,
                    temperature=temp,
                    max_tokens=int(max_tok),
                    tools=tools or []
                )
                db.add(agent)
                db.flush()
                
                # Add knowledge base relationships
                if kb_ids:
                    for kb_id in kb_ids:
                        kb = db.query(Knowledge).filter(Knowledge.id == kb_id).first()
                        if kb:
                            agent.knowledge_bases.append(kb)
                
                db.commit()
                return f"✅ Agent '{name}' saved successfully with {len(kb_ids) if kb_ids else 0} knowledge base(s)!"
                
        except Exception as e:
            return f"❌ Error saving agent: {str(e)}"
    
    def load_agent(agent_choice):
        """Load an agent for editing."""
        if not agent_choice or "No agents" in agent_choice or "Error" in agent_choice:
            return ("", "", "openai", "gpt-4o-mini", "", 0.7, 2000, [], [], "No agent selected")
        
        try:
            # Extract agent ID from choice
            agent_id = agent_choice.split("(")[1].rstrip(")")
            
            with SessionLocal() as db:
                agent = db.query(Agent).filter(Agent.id == agent_id).first()
                if not agent:
                    return ("", "", "openai", "gpt-4o-mini", "", 0.7, 2000, [], [], "Agent not found")
                
                # Get knowledge base IDs
                kb_ids = [str(kb.id) for kb in agent.knowledge_bases]
                
                return (
                    agent.name,
                    agent.description or "",
                    agent.llm_provider,
                    agent.llm_model,
                    agent.system_prompt,
                    agent.temperature,
                    agent.max_tokens,
                    agent.tools or [],
                    kb_ids,
                    f"Loaded agent: {agent.name}"
                )
        except Exception as e:
            return ("", "", "openai", "gpt-4o-mini", "", 0.7, 2000, [], [], f"Error: {str(e)}")
    
    def delete_agent(agent_choice):
        """Delete an agent."""
        if not agent_choice or "No agents" in agent_choice or "Error" in agent_choice:
            return "No agent selected", gr.update(choices=load_agents())
        
        try:
            agent_id = agent_choice.split("(")[1].rstrip(")")
            
            with SessionLocal() as db:
                agent = db.query(Agent).filter(Agent.id == agent_id).first()
                if not agent:
                    return "Agent not found", gr.update(choices=load_agents())
                
                agent_name = agent.name
                db.delete(agent)
                db.commit()
                
                return f"✅ Agent '{agent_name}' deleted", gr.update(choices=load_agents())
        except Exception as e:
            return f"❌ Error deleting agent: {str(e)}", gr.update(choices=load_agents())

    # Connect event handlers
    refresh_kb_btn.click(
        refresh_knowledge_bases,
        outputs=[knowledge_bases_select]
    )
    
    save_btn.click(
        save_agent,
        inputs=[
            agent_name, agent_desc, llm_provider, llm_model, 
            system_prompt, temperature, max_tokens, 
            tools_checklist, knowledge_bases_select
        ],
        outputs=[status],
    )
    
    load_btn.click(
        load_agent,
        inputs=[agents_list],
        outputs=[
            agent_name, agent_desc, llm_provider, llm_model,
            system_prompt, temperature, max_tokens,
            tools_checklist, knowledge_bases_select, status
        ]
    )
    
    delete_btn.click(
        delete_agent,
        inputs=[agents_list],
        outputs=[status, agents_list]
    )

