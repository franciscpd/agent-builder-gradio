"""Main Gradio interface."""

import gradio as gr
from typing import List, Tuple

from app.ui.agents_tab import create_agents_tab
from app.ui.chat_tab import create_chat_tab
from app.ui.knowledge_tab import create_knowledge_tab
from app.ui.workflows_tab import create_workflows_tab
from app.core.config import settings


def create_interface() -> gr.Blocks:
    """Create the main Gradio interface.

    Returns:
        Gradio Blocks interface
    """
    with gr.Blocks(
        title=settings.app_name,
        theme=gr.themes.Soft(),
    ) as demo:
        gr.Markdown(
            f"""
            # 🤖 {settings.app_name}
            
            **Multi-LLM Agent Builder with Visual Workflow Editor**
            
            Build, configure, and deploy AI agents with support for OpenAI, Anthropic, and Gemini.
            """
        )

        with gr.Tabs():
            with gr.Tab("💬 Chat"):
                create_chat_tab()

            with gr.Tab("🤖 Agents"):
                create_agents_tab()

            with gr.Tab("🔀 Workflows"):
                create_workflows_tab()

            with gr.Tab("📚 Knowledge Base"):
                create_knowledge_tab()

            with gr.Tab("📊 Metrics"):
                gr.Markdown("### Coming Soon\nMetrics and analytics dashboard.")

            with gr.Tab("📝 Templates"):
                gr.Markdown("### Coming Soon\nPre-configured agent and workflow templates.")

            with gr.Tab("⚙️ Settings"):
                gr.Markdown(
                    """
                    ### Settings
                    
                    Configure your API keys and preferences here.
                    
                    **Supported LLM Providers:**
                    - OpenAI (GPT-4, GPT-4o-mini, GPT-5)
                    - Anthropic (Claude)
                    - Google (Gemini)
                    """
                )

    return demo


def launch_ui():
    """Launch the Gradio interface."""
    demo = create_interface()
    demo.launch(
        server_name=settings.gradio_host,
        server_port=settings.gradio_port,
        share=settings.gradio_share,
    )


if __name__ == "__main__":
    launch_ui()

