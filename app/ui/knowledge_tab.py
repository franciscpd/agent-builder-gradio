"""Knowledge base tab for RAG system."""

import gradio as gr


def create_knowledge_tab():
    """Create the knowledge base management tab."""
    gr.Markdown("## Knowledge Base Management")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### Documents")
            documents_list = gr.Dropdown(
                label="Documents",
                choices=["No documents yet"],
                value=None,
            )
            
            with gr.Row():
                view_doc_btn = gr.Button("View", scale=1)
                delete_doc_btn = gr.Button("Delete", scale=1, variant="stop")
            
            gr.Markdown("### Search")
            search_query = gr.Textbox(
                label="Search Query",
                placeholder="Search knowledge base...",
            )
            search_btn = gr.Button("Search", variant="primary")
            
            top_k = gr.Slider(
                label="Results",
                minimum=1,
                maximum=20,
                value=5,
                step=1,
            )
        
        with gr.Column(scale=2):
            gr.Markdown("### Upload Documents")
            
            file_upload = gr.File(
                label="Upload File",
                file_types=[".txt", ".pdf", ".md", ".doc", ".docx"],
            )
            
            doc_title = gr.Textbox(
                label="Document Title",
                placeholder="Enter title (optional)",
            )
            
            doc_source = gr.Textbox(
                label="Source",
                placeholder="URL or source reference (optional)",
            )
            
            upload_btn = gr.Button("Upload & Process", variant="primary")
            
            upload_status = gr.Textbox(label="Status", interactive=False)
            
            gr.Markdown("### Search Results")
            search_results = gr.Textbox(
                label="Results",
                lines=10,
                interactive=False,
            )

    # Event handlers
    def upload_document(file, title, source):
        if file is None:
            return "Please select a file"
        return f"Uploaded: {file.name} (title: {title})"

    def search_knowledge(query, k):
        if not query:
            return "Please enter a search query"
        return f"Search results for '{query}' (top {k} results)"

    upload_btn.click(
        upload_document,
        inputs=[file_upload, doc_title, doc_source],
        outputs=[upload_status],
    )

    search_btn.click(
        search_knowledge,
        inputs=[search_query, top_k],
        outputs=[search_results],
    )

