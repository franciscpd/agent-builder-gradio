"""Agents tab for managing agents."""

import gradio as gr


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
            
            with gr.Row():
                save_btn = gr.Button("Save Agent", variant="primary")
                test_btn = gr.Button("Test Agent")
            
            status = gr.Textbox(label="Status", interactive=False)

    # Event handlers
    def save_agent(*args):
        return "Agent saved successfully!"

    save_btn.click(
        save_agent,
        inputs=[agent_name, agent_desc, llm_provider, llm_model, system_prompt, temperature, max_tokens, tools_checklist],
        outputs=[status],
    )

