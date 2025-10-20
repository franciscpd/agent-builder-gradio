"""Chat tab for testing agents."""

import gradio as gr
from typing import List, Tuple


def create_chat_tab():
    """Create the chat tab."""
    with gr.Row():
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(
                label="Chat with Agent",
                height=500,
            )
            
            with gr.Row():
                msg = gr.Textbox(
                    label="Message",
                    placeholder="Type your message here...",
                    scale=4,
                )
                submit_btn = gr.Button("Send", scale=1, variant="primary")

            with gr.Row():
                clear_btn = gr.Button("Clear")
                
        with gr.Column(scale=1):
            gr.Markdown("### Agent Selection")
            agent_dropdown = gr.Dropdown(
                label="Select Agent",
                choices=["Agent 1", "Agent 2", "Agent 3"],
                value="Agent 1",
            )
            
            gr.Markdown("### Settings")
            temperature = gr.Slider(
                label="Temperature",
                minimum=0.0,
                maximum=1.0,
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

    # Event handlers
    def respond(message: str, chat_history: List[Tuple[str, str]]):
        """Handle chat response."""
        bot_message = f"Echo: {message}"
        chat_history.append((message, bot_message))
        return "", chat_history

    msg.submit(respond, [msg, chatbot], [msg, chatbot])
    submit_btn.click(respond, [msg, chatbot], [msg, chatbot])
    clear_btn.click(lambda: None, None, chatbot, queue=False)

