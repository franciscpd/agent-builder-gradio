"""Tool manager for managing available tools."""

from typing import Dict, List, Any, Optional
import json

from app.services.agents.tools.base import Tool


class ToolManager:
    """Manager for agent tools."""

    def __init__(self):
        """Initialize tool manager."""
        self.tools: Dict[str, Tool] = {}

    def register_tool(self, tool: Tool) -> None:
        """Register a tool.

        Args:
            tool: Tool instance to register
        """
        self.tools[tool.name] = tool

    def get_tool(self, name: str) -> Optional[Tool]:
        """Get a tool by name.

        Args:
            name: Tool name

        Returns:
            Tool instance or None
        """
        return self.tools.get(name)

    def get_tool_schemas(self, tool_names: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Get schemas for tools.

        Args:
            tool_names: Optional list of tool names to get schemas for

        Returns:
            List of tool schemas
        """
        if tool_names:
            tools_to_use = [self.tools[name] for name in tool_names if name in self.tools]
        else:
            tools_to_use = list(self.tools.values())

        return [tool.get_schema() for tool in tools_to_use]

    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Execute a tool by name.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments

        Returns:
            Tool execution result
        """
        tool = self.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool not found: {tool_name}")

        return await tool.execute(**arguments)

    async def execute_tool_call(self, tool_call: Dict[str, Any]) -> str:
        """Execute a tool call from LLM response.

        Args:
            tool_call: Tool call dict from LLM

        Returns:
            Tool execution result as string
        """
        function = tool_call.get("function", {})
        tool_name = function.get("name")
        arguments_str = function.get("arguments", "{}")

        # Parse arguments
        try:
            arguments = json.loads(arguments_str) if isinstance(arguments_str, str) else arguments_str
        except json.JSONDecodeError:
            return f"Error: Invalid arguments for tool {tool_name}"

        # Execute tool
        try:
            result = await self.execute_tool(tool_name, arguments)
            return str(result)
        except Exception as e:
            return f"Error executing tool {tool_name}: {str(e)}"

    def list_tools(self) -> List[str]:
        """List all registered tools.

        Returns:
            List of tool names
        """
        return list(self.tools.keys())

