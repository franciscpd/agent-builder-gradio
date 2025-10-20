"""Anthropic LLM Provider implementation."""

from typing import Any, AsyncIterator, Dict, List, Optional
from anthropic import AsyncAnthropic

from app.core.config import settings
from app.services.llm.provider import LLMProvider


class AnthropicProvider(LLMProvider):
    """Anthropic (Claude) LLM Provider."""

    def __init__(
        self,
        model: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        api_key: Optional[str] = None,
        **kwargs: Any,
    ):
        """Initialize Anthropic provider."""
        super().__init__(model=model, temperature=temperature, max_tokens=max_tokens, **kwargs)
        self.client = AsyncAnthropic(api_key=api_key or settings.anthropic_api_key)

    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Generate a response from Anthropic Claude."""
        # Prepare parameters
        params = {
            "model": self.model,
            "messages": messages,
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            "temperature": kwargs.get("temperature", self.temperature),
        }

        # Add system prompt if provided
        if system_prompt:
            params["system"] = system_prompt

        # Add tools if provided
        if tools:
            params["tools"] = tools

        # Make API call
        try:
            response = await self.client.messages.create(**params)
            
            # Extract content
            content = ""
            tool_calls = []
            
            for block in response.content:
                if block.type == "text":
                    content += block.text
                elif block.type == "tool_use":
                    tool_calls.append({
                        "id": block.id,
                        "type": "function",
                        "function": {
                            "name": block.name,
                            "arguments": str(block.input),
                        },
                    })

            result = {
                "content": content,
                "role": response.role,
                "tool_calls": tool_calls,
                "finish_reason": response.stop_reason,
                "usage": {
                    "prompt_tokens": response.usage.input_tokens,
                    "completion_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens,
                },
            }

            return result

        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")

    async def generate_stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Generate a streaming response from Anthropic Claude."""
        # Prepare parameters
        params = {
            "model": self.model,
            "messages": messages,
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            "temperature": kwargs.get("temperature", self.temperature),
            "stream": True,
        }

        # Add system prompt if provided
        if system_prompt:
            params["system"] = system_prompt

        # Make streaming API call
        try:
            async with self.client.messages.stream(**params) as stream:
                async for text in stream.text_stream:
                    yield text

        except Exception as e:
            raise Exception(f"Anthropic streaming error: {str(e)}")

    def get_token_count(self, text: str) -> int:
        """Get approximate token count for text."""
        # Rough approximation: ~4 characters per token
        return len(text) // 4

