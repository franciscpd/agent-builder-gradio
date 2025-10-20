"""Metadata extraction tool."""

import re
import json
from typing import Any, Dict

from app.services.agents.tools.base import Tool


class MetadataExtractorTool(Tool):
    """Tool for extracting metadata from text."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "extract_metadata"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "Extract structured metadata from text, such as dates, emails, "
            "phone numbers, and other key information."
        )

    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for LLM function calling."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "text": {
                            "type": "string",
                            "description": "The text to extract metadata from",
                        },
                    },
                    "required": ["text"],
                },
            },
        }

    async def execute(self, text: str, **kwargs: Any) -> str:
        """Execute metadata extraction.

        Args:
            text: Text to extract metadata from
            **kwargs: Additional arguments

        Returns:
            Extracted metadata as JSON string
        """
        metadata = {}

        # Extract emails
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if emails:
            metadata["emails"] = list(set(emails))

        # Extract phone numbers (simple pattern)
        phones = re.findall(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text)
        if phones:
            metadata["phone_numbers"] = list(set(phones))

        # Extract URLs
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
        if urls:
            metadata["urls"] = list(set(urls))

        # Extract dates (simple patterns)
        dates = re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', text)
        if dates:
            metadata["dates"] = list(set(dates))

        # Basic statistics
        metadata["word_count"] = len(text.split())
        metadata["character_count"] = len(text)
        metadata["line_count"] = len(text.split("\n"))

        return json.dumps(metadata, indent=2)

