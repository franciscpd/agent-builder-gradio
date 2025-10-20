"""Workflow engine for executing workflows."""

from typing import Any, Dict, List, Optional
import uuid
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.workflow import Workflow as WorkflowModel
from app.models.execution import ExecutionLog
from app.services.workflow.nodes import NodeExecutor


class WorkflowEngine:
    """Engine for executing workflows."""

    def __init__(self, db: Session):
        """Initialize workflow engine.

        Args:
            db: Database session
        """
        self.db = db
        self.node_executor = NodeExecutor()

    def _load_workflow(self, workflow_id: str) -> WorkflowModel:
        """Load workflow from database.

        Args:
            workflow_id: Workflow UUID

        Returns:
            Workflow model instance

        Raises:
            ValueError: If workflow not found
        """
        workflow = (
            self.db.query(WorkflowModel)
            .filter(WorkflowModel.id == uuid.UUID(workflow_id))
            .first()
        )
        if not workflow:
            raise ValueError(f"Workflow not found: {workflow_id}")
        return workflow

    def _build_execution_graph(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Build execution graph from nodes and edges.

        Args:
            nodes: List of node definitions
            edges: List of edge definitions

        Returns:
            Execution graph
        """
        # Build adjacency list
        graph = {}
        node_map = {node["id"]: node for node in nodes}

        for node in nodes:
            graph[node["id"]] = {
                "node": node,
                "next": [],
            }

        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            if source and target:
                graph[source]["next"].append(target)

        return {"graph": graph, "node_map": node_map}

    def _find_start_node(self, graph: Dict[str, Any]) -> Optional[str]:
        """Find the start node (input node or node with no incoming edges).

        Args:
            graph: Execution graph

        Returns:
            Start node ID or None
        """
        adj_list = graph["graph"]
        node_map = graph["node_map"]

        # Find nodes with no incoming edges
        has_incoming = set()
        for node_id, data in adj_list.items():
            for next_id in data["next"]:
                has_incoming.add(next_id)

        # Start nodes have no incoming edges
        start_candidates = [
            node_id for node_id in adj_list.keys() if node_id not in has_incoming
        ]

        # Prefer input nodes
        for node_id in start_candidates:
            if node_map[node_id].get("type") == "input":
                return node_id

        # Otherwise return first candidate
        return start_candidates[0] if start_candidates else None

    async def execute(
        self,
        workflow_id: str,
        input_data: Dict[str, Any],
        conversation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute a workflow.

        Args:
            workflow_id: Workflow UUID
            input_data: Input data for the workflow
            conversation_id: Optional conversation ID

        Returns:
            Execution result
        """
        # Load workflow
        workflow = self._load_workflow(workflow_id)

        # Create execution log
        execution_log = ExecutionLog(
            execution_type="workflow",
            workflow_id=workflow.id,
            conversation_id=uuid.UUID(conversation_id) if conversation_id else None,
            status="running",
            input_data=input_data,
        )
        self.db.add(execution_log)
        self.db.commit()

        try:
            # Build execution graph
            exec_graph = self._build_execution_graph(workflow.nodes, workflow.edges)

            # Initialize state
            state = {"input": input_data.get("input", ""), **input_data}

            # Find start node
            current_node_id = self._find_start_node(exec_graph)
            if not current_node_id:
                raise ValueError("No start node found in workflow")

            # Execute nodes
            visited = set()
            max_steps = 100
            steps = 0

            while current_node_id and steps < max_steps:
                if current_node_id in visited:
                    # Prevent infinite loops (simple check)
                    break

                visited.add(current_node_id)
                steps += 1

                # Get node
                node_data = exec_graph["node_map"][current_node_id]
                node_type = node_data.get("type", "agent")
                node_params = node_data.get("params", {})

                # Execute node
                state = await self.node_executor.execute_node(
                    node_type=node_type,
                    state=state,
                    **node_params,
                )

                # Determine next node
                next_nodes = exec_graph["graph"][current_node_id]["next"]

                if not next_nodes:
                    # End of workflow
                    break

                # Handle conditional branching
                if node_type == "condition":
                    condition_result = state.get("_condition_result", False)
                    # For simplicity, take first or second next node based on condition
                    if condition_result and len(next_nodes) > 0:
                        current_node_id = next_nodes[0]
                    elif not condition_result and len(next_nodes) > 1:
                        current_node_id = next_nodes[1]
                    else:
                        current_node_id = next_nodes[0] if next_nodes else None
                else:
                    # Default: take first next node
                    current_node_id = next_nodes[0] if next_nodes else None

            # Get output
            output = state.get("_workflow_output", state)

            # Update execution log
            execution_log.status = "success"
            execution_log.output_data = {"output": output}
            execution_log.completed_at = datetime.utcnow()
            execution_log.execution_time = (
                execution_log.completed_at - execution_log.started_at
            ).total_seconds()
            self.db.commit()

            return {
                "output": output,
                "execution_id": str(execution_log.id),
                "steps": steps,
                "state": state,
            }

        except Exception as e:
            # Update execution log with error
            execution_log.status = "failed"
            execution_log.error_message = str(e)
            execution_log.completed_at = datetime.utcnow()
            self.db.commit()

            raise Exception(f"Workflow execution failed: {str(e)}")

