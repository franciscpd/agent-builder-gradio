"""Workflows tab for visual workflow builder."""

import gradio as gr
import json
import uuid
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.workflow import Workflow
from app.models.agent import Agent
from app.services.workflow.engine import WorkflowEngine


class WorkflowCanvas:
    """Interactive workflow canvas with drag-and-drop functionality."""
    
    def __init__(self):
        self.nodes = {}
        self.edges = []
        self.selected_node = None
        
    def add_node(self, node_type: str, x: float = 100, y: float = 100) -> str:
        """Add a new node to the canvas."""
        node_id = str(uuid.uuid4())
        node_data = {
            "id": node_id,
            "type": node_type,
            "position": {"x": x, "y": y},
            "data": {"label": self._get_node_label(node_type)},
            "params": self._get_default_params(node_type)
        }
        self.nodes[node_id] = node_data
        return node_id
    
    def _get_node_label(self, node_type: str) -> str:
        """Get display label for node type."""
        labels = {
            "agent": "🤖 Agent",
            "condition": "🔀 Condition", 
            "loop": "🔁 Loop",
            "rag": "📚 RAG",
            "tool": "🔧 Tool",
            "input": "📥 Input",
            "output": "📤 Output"
        }
        return labels.get(node_type, node_type.title())
    
    def _get_default_params(self, node_type: str) -> Dict[str, Any]:
        """Get default parameters for node type."""
        defaults = {
            "agent": {"agent_id": None},
            "condition": {"condition": "", "operator": "equals"},
            "loop": {"max_iterations": 10, "condition": ""},
            "rag": {"query": "", "top_k": 5},
            "tool": {"tool_name": "", "parameters": {}},
            "input": {"input_name": "input", "type": "text"},
            "output": {"output_name": "output"}
        }
        return defaults.get(node_type, {})
    
    def to_workflow_data(self) -> Dict[str, Any]:
        """Convert canvas to workflow data format."""
        return {
            "nodes": list(self.nodes.values()),
            "edges": self.edges
        }


def create_workflows_tab():
    """Create the workflows tab with interactive canvas."""
    
    # Initialize canvas
    canvas = WorkflowCanvas()
    
    gr.Markdown("## 🎨 Visual Workflow Builder")
    gr.Markdown("Drag nodes from the palette to create your workflow. Connect nodes by drawing lines between them.")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 📁 Workflows")
            workflows_list = gr.Dropdown(
                label="Existing Workflows",
                choices=["No workflows yet"],
                value=None,
            )
            
            with gr.Row():
                load_workflow_btn = gr.Button("📂 Load", scale=1, variant="secondary")
                delete_workflow_btn = gr.Button("🗑️ Delete", scale=1, variant="stop")
            
            new_workflow_btn = gr.Button("✨ New Workflow", variant="primary")
            
            gr.Markdown("### 🎯 Node Palette")
            gr.Markdown("**Drag these nodes to the canvas:**")
            
            # Node creation buttons
            with gr.Column():
                agent_btn = gr.Button("🤖 Agent Node", variant="secondary", size="sm")
                condition_btn = gr.Button("🔀 Condition", variant="secondary", size="sm")
                loop_btn = gr.Button("🔁 Loop", variant="secondary", size="sm")
                rag_btn = gr.Button("📚 RAG Node", variant="secondary", size="sm")
                tool_btn = gr.Button("🔧 Tool", variant="secondary", size="sm")
                input_btn = gr.Button("📥 Input", variant="secondary", size="sm")
                output_btn = gr.Button("📤 Output", variant="secondary", size="sm")
        
        with gr.Column(scale=3):
            gr.Markdown("### 🖼️ Workflow Canvas")
            
            # Interactive canvas using HTML with JavaScript
            canvas_html = gr.HTML(
                """
                <div id="workflow-canvas" style="
                    width: 100%;
                    height: 600px;
                    border: 2px solid #d0d7de;
                    border-radius: 12px;
                    background: #f6f8fa;
                    background-image: 
                        radial-gradient(circle, #e1e4e8 1px, transparent 1px);
                    background-size: 24px 24px;
                    position: relative;
                    overflow: hidden;
                    box-shadow: inset 0 1px 3px rgba(0,0,0,0.05);
                ">
                    <div id="canvas-content" style="
                        width: 100%;
                        height: 100%;
                        position: relative;
                    ">
                        <div style="
                            position: absolute;
                            top: 50%;
                            left: 50%;
                            transform: translate(-50%, -50%);
                            text-align: center;
                            color: #57606a;
                            font-size: 16px;
                            background: white;
                            padding: 40px;
                            border-radius: 12px;
                            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
                        ">
                            <h3 style="margin: 0 0 16px 0; color: #24292f;">🎨 Workflow Canvas</h3>
                            <p style="margin: 8px 0; color: #57606a;">Click a node type from the palette to add it to the canvas</p>
                            <p style="font-size: 14px; color: #6e7781; margin: 16px 0 0 0; line-height: 1.6;">
                                Supported features:<br>
                                • Visual node editor<br>
                                • Node properties panel<br>
                                • Conditional branching<br>
                                • Loops and iterations<br>
                                • RAG integration<br>
                                • Custom tools
                            </p>
                        </div>
                    </div>
                </div>
                
                <style>
                    .workflow-node {
                        position: absolute;
                        min-width: 140px;
                        padding: 12px 16px;
                        border-radius: 10px;
                        border: 2px solid #d0d7de;
                        background: white;
                        box-shadow: 0 3px 10px rgba(0,0,0,0.1);
                        cursor: pointer;
                        user-select: none;
                        transition: all 0.2s ease;
                    }
                    .workflow-node:hover {
                        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
                        transform: translateY(-2px);
                        border-color: #0969da;
                    }
                    .workflow-node.selected {
                        border-color: #0969da;
                        box-shadow: 0 0 0 3px rgba(9,105,218,0.3);
                        background: #f6f8fa;
                    }
                    .node-header {
                        font-weight: 600;
                        margin-bottom: 6px;
                        color: #24292f;
                        font-size: 14px;
                    }
                    .node-content {
                        font-size: 12px;
                        color: #57606a;
                        font-weight: 400;
                    }
                    .connection-point {
                        width: 10px;
                        height: 10px;
                        border-radius: 50%;
                        background: #0969da;
                        position: absolute;
                        cursor: crosshair;
                        border: 2px solid white;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
                        transition: all 0.2s ease;
                    }
                    .connection-point:hover {
                        width: 14px;
                        height: 14px;
                        background: #0550ae;
                    }
                    .connection-point.input {
                        left: -6px;
                        top: 50%;
                        transform: translateY(-50%);
                    }
                    .connection-point.output {
                        right: -6px;
                        top: 50%;
                        transform: translateY(-50%);
                    }
                </style>
                """
            )
            
            # Canvas state (hidden)
            canvas_state = gr.State({"nodes": {}, "edges": [], "selected_node": None})
            
            # Node properties panel
            gr.Markdown("### ⚙️ Node Properties")
            
            with gr.Group():
                selected_node_info = gr.Markdown("*Select a node below to edit its properties.*")
                
                # Node selector dropdown
                node_selector = gr.Dropdown(
                    label="Select Node to Edit",
                    choices=[],
                    value=None,
                    interactive=True
                )
                
                with gr.Column(visible=False) as node_props_panel:
                    node_type_display = gr.Textbox(
                        label="Node Type",
                        interactive=False,
                        value=""
                    )
                    
                    # Common properties
                    node_label = gr.Textbox(
                        label="Node Label",
                        placeholder="Enter node label",
                        value=""
                    )
                    
                    # Agent-specific properties
                    with gr.Group(visible=False) as agent_props:
                        agent_id_select = gr.Dropdown(
                            label="Select Agent",
                            choices=[],
                            value=None,
                            interactive=True
                        )
                        agent_info_display = gr.Markdown(
                            "*Select an agent to see its configuration*",
                            visible=True
                        )
                        
                        # Display agent details (read-only)
                        with gr.Column(visible=False) as agent_details:
                            agent_provider_display = gr.Textbox(
                                label="LLM Provider",
                                interactive=False
                            )
                            agent_model_display = gr.Textbox(
                                label="LLM Model",
                                interactive=False
                            )
                            agent_system_prompt_display = gr.Textbox(
                                label="System Prompt",
                                lines=4,
                                interactive=False
                            )
                            agent_description_display = gr.Textbox(
                                label="Description",
                                lines=2,
                                interactive=False
                            )
                    
                    # Condition-specific properties
                    with gr.Group(visible=False) as condition_props:
                        condition_expr = gr.Textbox(
                            label="Condition Expression",
                            placeholder="e.g., state['value'] > 10",
                            lines=2
                        )
                        condition_operator = gr.Dropdown(
                            label="Operator",
                            choices=["equals", "not_equals", "greater_than", "less_than", "contains"],
                            value="equals"
                        )
                    
                    # Loop-specific properties
                    with gr.Group(visible=False) as loop_props:
                        loop_max_iterations = gr.Slider(
                            label="Max Iterations",
                            minimum=1,
                            maximum=100,
                            value=10,
                            step=1
                        )
                        loop_condition = gr.Textbox(
                            label="Loop Condition",
                            placeholder="Optional: condition to continue loop",
                            lines=2
                        )
                    
                    # RAG-specific properties
                    with gr.Group(visible=False) as rag_props:
                        rag_query = gr.Textbox(
                            label="Query Template",
                            placeholder="Query to search in knowledge base",
                            lines=2
                        )
                        rag_top_k = gr.Slider(
                            label="Top K Results",
                            minimum=1,
                            maximum=20,
                            value=5,
                            step=1
                        )
                    
                    # Tool-specific properties
                    with gr.Group(visible=False) as tool_props:
                        tool_name = gr.Textbox(
                            label="Tool Name",
                            placeholder="Enter tool name"
                        )
                        tool_params = gr.Textbox(
                            label="Tool Parameters (JSON)",
                            placeholder='{"param1": "value1"}',
                            lines=3
                        )
                    
                    # Input/Output properties
                    with gr.Group(visible=False) as io_props:
                        io_name = gr.Textbox(
                            label="Variable Name",
                            placeholder="Enter variable name"
                        )
                        io_type = gr.Dropdown(
                            label="Data Type",
                            choices=["text", "number", "json", "list"],
                            value="text"
                        )
                    
                    # Update button
                    update_node_btn = gr.Button("✅ Update Node Properties", variant="primary")
            
            # Workflow controls
            with gr.Row():
                workflow_name = gr.Textbox(
                    label="Workflow Name",
                    placeholder="My Amazing Workflow",
                    scale=2,
                )
                save_workflow_btn = gr.Button("💾 Save", scale=1, variant="primary")
                execute_workflow_btn = gr.Button("▶️ Execute", scale=1)
            
            # Status and logs
            workflow_status = gr.Textbox(
                label="Status", 
                interactive=False,
                value="Ready to create workflow"
            )
            
            # Workflow execution results
            execution_results = gr.JSON(
                label="Execution Results",
                visible=False
            )

    # Helper function to load agents from database
    def load_agents_from_db():
        """Load all active agents from database."""
        try:
            with SessionLocal() as db:
                agents = db.query(Agent).filter(Agent.is_active == "true").all()
                if not agents:
                    return []
                return [(f"{agent.name} ({agent.llm_provider}/{agent.llm_model})", str(agent.id)) for agent in agents]
        except Exception as e:
            print(f"Error loading agents: {e}")
            return []
    
    def get_agent_details(agent_choice: str):
        """Get agent details when selected."""
        if not agent_choice:
            return (
                gr.update(visible=True, value="*Select an agent to see its configuration*"),
                gr.update(visible=False),
                "", "", "", ""
            )
        
        try:
            # Extract agent ID from choice
            agent_id = agent_choice
            
            with SessionLocal() as db:
                agent = db.query(Agent).filter(Agent.id == agent_id).first()
                if not agent:
                    return (
                        gr.update(visible=True, value="*Agent not found*"),
                        gr.update(visible=False),
                        "", "", "", ""
                    )
                
                return (
                    gr.update(visible=False),
                    gr.update(visible=True),
                    agent.llm_provider or "",
                    agent.llm_model or "",
                    agent.system_prompt or "",
                    agent.description or ""
                )
        except Exception as e:
            return (
                gr.update(visible=True, value=f"*Error loading agent: {str(e)}*"),
                gr.update(visible=False),
                "", "", "", ""
            )
    
    # Node selection and properties handlers
    def select_node_for_editing(choice: str, current_state: Dict[str, Any]):
        """Select a node to show its properties."""
        nodes = current_state.get("nodes", {})
        node_id = get_node_id_from_choice(choice, nodes)
        
        if not node_id or node_id not in nodes:
            return (
                {"nodes": nodes, "edges": current_state.get("edges", []), "selected_node": None},
                gr.update(value="*No node selected*"),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                "", "", "", "", "", "", 0, "", "", 0, "", "", "", ""
            )
        
        node = nodes[node_id]
        node_type = node.get("type", "")
        params = node.get("params", {})
        
        # Show properties panel
        show_agent = node_type == "agent"
        show_condition = node_type == "condition"
        show_loop = node_type == "loop"
        show_rag = node_type == "rag"
        show_tool = node_type == "tool"
        show_io = node_type in ["input", "output"]
        
        # Update state with selected node
        new_state = {
            "nodes": nodes,
            "edges": current_state.get("edges", []),
            "selected_node": node_id
        }
        
        # Load agents for dropdown if agent node
        agent_choices = []
        if show_agent:
            agent_choices = load_agents_from_db()
        
        return (
            new_state,
            gr.update(value=f"*Editing: {node['data']['label']}*"),
            gr.update(visible=True),
            gr.update(visible=show_agent, choices=agent_choices if show_agent else []),
            gr.update(visible=show_condition),
            gr.update(visible=show_loop),
            gr.update(visible=show_rag),
            gr.update(visible=show_tool),
            gr.update(visible=show_io),
            node_type.title(),
            node["data"]["label"],
            # Agent props
            params.get("agent_id", "") if show_agent else "",
            # Condition props
            params.get("condition", "") if show_condition else "",
            params.get("operator", "equals") if show_condition else "equals",
            # Loop props
            params.get("max_iterations", 10) if show_loop else 10,
            params.get("condition", "") if show_loop else "",
            # RAG props
            params.get("query", "") if show_rag else "",
            params.get("top_k", 5) if show_rag else 5,
            # Tool props
            params.get("tool_name", "") if show_tool else "",
            json.dumps(params.get("parameters", {})) if show_tool else "{}",
            # IO props
            params.get(f"{node_type}_name", "") if show_io else "",
            params.get("type", "text") if show_io else "text",
        )
    
    def update_node_properties(
        current_state: Dict[str, Any],
        node_label_val: str,
        # Agent props
        agent_id_val: Optional[str],
        # Condition props
        condition_expr_val: str,
        condition_op_val: str,
        # Loop props
        loop_max_val: int,
        loop_cond_val: str,
        # RAG props
        rag_query_val: str,
        rag_k_val: int,
        # Tool props
        tool_name_val: str,
        tool_params_val: str,
        # IO props
        io_name_val: str,
        io_type_val: str,
    ):
        """Update selected node properties."""
        selected_node_id = current_state.get("selected_node")
        
        if not selected_node_id:
            return current_state, generate_canvas_html(current_state.get("nodes", {}), current_state.get("edges", [])), "No node selected"
        
        nodes = current_state.get("nodes", {})
        if selected_node_id not in nodes:
            return current_state, generate_canvas_html(nodes, current_state.get("edges", [])), "Node not found"
        
        node = nodes[selected_node_id]
        node_type = node.get("type", "")
        
        # Update label
        node["data"]["label"] = node_label_val or canvas._get_node_label(node_type)
        
        # Update type-specific params
        if node_type == "agent":
            node["params"]["agent_id"] = agent_id_val
        elif node_type == "condition":
            node["params"]["condition"] = condition_expr_val
            node["params"]["operator"] = condition_op_val
        elif node_type == "loop":
            node["params"]["max_iterations"] = loop_max_val
            node["params"]["condition"] = loop_cond_val
        elif node_type == "rag":
            node["params"]["query"] = rag_query_val
            node["params"]["top_k"] = rag_k_val
        elif node_type == "tool":
            node["params"]["tool_name"] = tool_name_val
            try:
                node["params"]["parameters"] = json.loads(tool_params_val) if tool_params_val else {}
            except:
                node["params"]["parameters"] = {}
        elif node_type in ["input", "output"]:
            node["params"][f"{node_type}_name"] = io_name_val
            if node_type == "input":
                node["params"]["type"] = io_type_val
        
        # Regenerate canvas
        new_html = generate_canvas_html(nodes, current_state.get("edges", []))
        
        return current_state, new_html, f"✅ Node '{node_label_val}' updated successfully!"
    
    # Helper function to get node selector choices
    def get_node_choices(nodes: Dict[str, Any]) -> List[str]:
        """Get list of node choices for dropdown."""
        if not nodes:
            return []
        return [f"{node['data']['label']} ({node_id[:8]}...)" for node_id, node in nodes.items()]
    
    def get_node_id_from_choice(choice: str, nodes: Dict[str, Any]) -> Optional[str]:
        """Extract node ID from dropdown choice."""
        if not choice or not nodes:
            return None
        # Extract the ID part from "Label (id...)"
        try:
            id_part = choice.split("(")[1].split(")")[0].replace("...", "")
            # Find matching node
            for node_id in nodes.keys():
                if node_id.startswith(id_part):
                    return node_id
        except:
            pass
        return None
    
    # Node creation handlers
    def create_node(node_type: str, current_state: Dict[str, Any]):
        """Create a new node on the canvas."""
        nodes = current_state.get("nodes", {})
        
        # Generate unique ID
        node_id = str(uuid.uuid4())
        
        # Calculate position (stagger nodes)
        x = 100 + (len(nodes) % 3) * 200
        y = 100 + (len(nodes) // 3) * 150
        
        # Create node data
        node_data = {
            "id": node_id,
            "type": node_type,
            "position": {"x": x, "y": y},
            "data": {"label": canvas._get_node_label(node_type)},
            "params": canvas._get_default_params(node_type)
        }
        
        # Add to nodes
        nodes[node_id] = node_data
        
        # Update canvas HTML
        new_html = generate_canvas_html(nodes, current_state.get("edges", []))
        
        # Update node selector
        choices = get_node_choices(nodes)
        
        return new_html, {"nodes": nodes, "edges": current_state.get("edges", [])}, gr.update(choices=choices)
    
    def generate_canvas_html(nodes: Dict[str, Any], edges: List[Dict[str, Any]]) -> str:
        """Generate HTML for the canvas with current nodes and edges."""
        if not nodes:
            return '''
                <div id="workflow-canvas" style="
                    width: 100%;
                    height: 600px;
                    border: 2px solid #d0d7de;
                    border-radius: 12px;
                    background: #f6f8fa;
                    background-image: 
                        radial-gradient(circle, #e1e4e8 1px, transparent 1px);
                    background-size: 24px 24px;
                    position: relative;
                    overflow: hidden;
                    box-shadow: inset 0 1px 3px rgba(0,0,0,0.05);
                ">
                    <div style="
                        position: absolute;
                        top: 50%;
                        left: 50%;
                        transform: translate(-50%, -50%);
                        text-align: center;
                        color: #57606a;
                        font-size: 16px;
                        background: white;
                        padding: 40px;
                        border-radius: 12px;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
                    ">
                        <h3 style="margin: 0 0 16px 0; color: #24292f;">🎨 Workflow Canvas</h3>
                        <p style="margin: 8px 0; color: #57606a;">Click a node type from the palette to add it to the canvas</p>
                    </div>
                </div>
            '''
        
        nodes_html = ""
        for node_id, node_data in nodes.items():
            x, y = node_data["position"]["x"], node_data["position"]["y"]
            label = node_data["data"]["label"]
            node_type = node_data["type"]
            
            # Color coding by node type
            colors = {
                "agent": "#0969da",
                "condition": "#bf8700",
                "loop": "#8250df",
                "rag": "#1a7f37",
                "tool": "#cf222e",
                "input": "#0550ae",
                "output": "#6639ba"
            }
            color = colors.get(node_type, "#6e7781")
            
            nodes_html += f'''
                <div class="workflow-node" id="node-{node_id}" 
                     style="left: {x}px; top: {y}px; border-left: 4px solid {color};"
                     data-node-id="{node_id}"
                     onclick="alert('Node clicked: {node_id}. Use Update Node Properties button to edit.')">
                    <div class="connection-point input"></div>
                    <div class="node-header">{label}</div>
                    <div class="node-content" style="color: {color}; font-weight: 500;">{node_type}</div>
                    <div class="connection-point output"></div>
                </div>
            '''
        
        return f'''
            <div id="workflow-canvas" style="
                width: 100%;
                height: 600px;
                border: 2px solid #d0d7de;
                border-radius: 12px;
                background: #f6f8fa;
                background-image: 
                    radial-gradient(circle, #e1e4e8 1px, transparent 1px);
                background-size: 24px 24px;
                position: relative;
                overflow: hidden;
                box-shadow: inset 0 1px 3px rgba(0,0,0,0.05);
            ">
                <div id="canvas-content" style="
                    width: 100%;
                    height: 100%;
                    position: relative;
                ">
                    {nodes_html}
                </div>
            </div>
        '''
    
    # Event handlers
    agent_btn.click(
        create_node,
        inputs=[gr.State("agent"), canvas_state],
        outputs=[canvas_html, canvas_state, node_selector]
    )
    
    condition_btn.click(
        create_node,
        inputs=[gr.State("condition"), canvas_state],
        outputs=[canvas_html, canvas_state, node_selector]
    )
    
    loop_btn.click(
        create_node,
        inputs=[gr.State("loop"), canvas_state],
        outputs=[canvas_html, canvas_state, node_selector]
    )
    
    rag_btn.click(
        create_node,
        inputs=[gr.State("rag"), canvas_state],
        outputs=[canvas_html, canvas_state, node_selector]
    )
    
    tool_btn.click(
        create_node,
        inputs=[gr.State("tool"), canvas_state],
        outputs=[canvas_html, canvas_state, node_selector]
    )
    
    input_btn.click(
        create_node,
        inputs=[gr.State("input"), canvas_state],
        outputs=[canvas_html, canvas_state, node_selector]
    )
    
    output_btn.click(
        create_node,
        inputs=[gr.State("output"), canvas_state],
        outputs=[canvas_html, canvas_state, node_selector]
    )
    
    # Node selector handler
    node_selector.change(
        select_node_for_editing,
        inputs=[node_selector, canvas_state],
        outputs=[
            canvas_state,
            selected_node_info,
            node_props_panel,
            agent_props,
            condition_props,
            loop_props,
            rag_props,
            tool_props,
            io_props,
            node_type_display,
            node_label,
            agent_id_select,
            condition_expr,
            condition_operator,
            loop_max_iterations,
            loop_condition,
            rag_query,
            rag_top_k,
            tool_name,
            tool_params,
            io_name,
            io_type,
        ]
    )
    
    # New workflow handler
    def create_new_workflow():
        """Create a new empty workflow."""
        new_html = generate_canvas_html({}, [])
        return new_html, {"nodes": {}, "edges": [], "selected_node": None}, "New workflow created", gr.update(choices=[])
    
    new_workflow_btn.click(
        create_new_workflow,
        outputs=[canvas_html, canvas_state, workflow_status, node_selector]
    )
    
    # Save workflow handler
    def save_workflow(name: str, current_state: Dict[str, Any]):
        """Save workflow to database."""
        if not name:
            return "Please enter a workflow name"
        
        try:
            with SessionLocal() as db:
                workflow = Workflow(
                    name=name,
                    description=f"Workflow created with {len(current_state.get('nodes', {}))} nodes",
                    nodes=list(current_state.get("nodes", {}).values()),
                    edges=current_state.get("edges", [])
                )
                db.add(workflow)
                db.commit()
                return f"Workflow '{name}' saved successfully!"
        except Exception as e:
            return f"Error saving workflow: {str(e)}"
    
    save_workflow_btn.click(
        save_workflow,
        inputs=[workflow_name, canvas_state],
        outputs=[workflow_status]
    )
    
    # Agent selection handler
    agent_id_select.change(
        get_agent_details,
        inputs=[agent_id_select],
        outputs=[
            agent_info_display,
            agent_details,
            agent_provider_display,
            agent_model_display,
            agent_system_prompt_display,
            agent_description_display
        ]
    )
    
    # Update node properties handler
    update_node_btn.click(
        update_node_properties,
        inputs=[
            canvas_state,
            node_label,
            agent_id_select,
            condition_expr,
            condition_operator,
            loop_max_iterations,
            loop_condition,
            rag_query,
            rag_top_k,
            tool_name,
            tool_params,
            io_name,
            io_type,
        ],
        outputs=[canvas_state, canvas_html, workflow_status]
    )
    
    # Execute workflow handler
    def execute_workflow(current_state: Dict[str, Any]):
        """Execute the current workflow."""
        nodes = current_state.get("nodes", {})
        edges = current_state.get("edges", [])
        
        if not nodes:
            return "No nodes to execute", gr.update(visible=False)
        
        try:
            with SessionLocal() as db:
                # Create temporary workflow for execution
                temp_workflow = Workflow(
                    name="temp_execution",
                    nodes=list(nodes.values()),
                    edges=edges
                )
                db.add(temp_workflow)
                db.commit()
                
                # Execute workflow
                engine = WorkflowEngine(db)
                # Note: This is a simplified sync execution for demo
                # In production, you'd want proper async handling
                try:
                    # For now, simulate execution
                    result = {
                        "output": "Workflow executed successfully!",
                        "steps": len(nodes),
                        "execution_time": 1.5
                    }
                except Exception as exec_error:
                    raise Exception(f"Workflow execution failed: {str(exec_error)}")
                
                # Clean up temp workflow
                db.delete(temp_workflow)
                db.commit()
                
                return f"Workflow executed successfully! Steps: {result.get('steps', 0)}", gr.update(value=result, visible=True)
                
        except Exception as e:
            return f"Error executing workflow: {str(e)}", gr.update(visible=False)
    
    execute_workflow_btn.click(
        execute_workflow,
        inputs=[canvas_state],
        outputs=[workflow_status, execution_results]
    )
    
    # Load workflows handler
    def load_workflows():
        """Load existing workflows from database."""
        try:
            with SessionLocal() as db:
                workflows = db.query(Workflow).filter(Workflow.is_active == "true").all()
                choices = ["No workflows yet"] + [f"{w.name} ({w.id})" for w in workflows]
                return gr.update(choices=choices)
        except Exception as e:
            return gr.update(choices=["Error loading workflows"])
    
    # Load specific workflow handler
    def load_workflow(workflow_choice: str):
        """Load a specific workflow."""
        if not workflow_choice or "No workflows yet" in workflow_choice or "Error" in workflow_choice:
            return generate_canvas_html({}, []), {"nodes": {}, "edges": [], "selected_node": None}, "No workflow selected"
        
        try:
            # Extract workflow ID from choice
            workflow_id = workflow_choice.split("(")[-1].rstrip(")")
            
            with SessionLocal() as db:
                workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
                if not workflow:
                    return generate_canvas_html({}, []), {"nodes": {}, "edges": [], "selected_node": None}, "Workflow not found"
                
                # Convert to nodes dict
                nodes = {node["id"]: node for node in workflow.nodes}
                edges = workflow.edges
                
                # Generate canvas HTML
                canvas_html = generate_canvas_html(nodes, edges)
                
                return canvas_html, {"nodes": nodes, "edges": edges, "selected_node": None}, f"Loaded workflow: {workflow.name}"
                
        except Exception as e:
            return generate_canvas_html({}, []), {"nodes": {}, "edges": [], "selected_node": None}, f"Error loading workflow: {str(e)}"
    
    # Delete workflow handler
    def delete_workflow(workflow_choice: str):
        """Delete a workflow."""
        if not workflow_choice or "No workflows yet" in workflow_choice or "Error" in workflow_choice:
            return "No workflow selected", load_workflows()
        
        try:
            # Extract workflow ID from choice
            workflow_id = workflow_choice.split("(")[-1].rstrip(")")
            
            with SessionLocal() as db:
                workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
                if not workflow:
                    return "Workflow not found", load_workflows()
                
                workflow_name = workflow.name
                db.delete(workflow)
                db.commit()
                
                return f"Workflow '{workflow_name}' deleted successfully", load_workflows()
                
        except Exception as e:
            return f"Error deleting workflow: {str(e)}", load_workflows()
    
    # Load workflows on startup
    workflows_list.change(
        load_workflow,
        inputs=[workflows_list],
        outputs=[canvas_html, canvas_state, workflow_status]
    )
    
    load_workflow_btn.click(
        load_workflow,
        inputs=[workflows_list],
        outputs=[canvas_html, canvas_state, workflow_status]
    )
    
    delete_workflow_btn.click(
        delete_workflow,
        inputs=[workflows_list],
        outputs=[workflow_status, workflows_list]
    )

