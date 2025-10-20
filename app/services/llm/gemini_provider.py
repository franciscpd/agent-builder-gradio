"""Google Gemini LLM Provider implementation."""

from typing import Any, AsyncIterator, Dict, List, Optional
import google.generativeai as genai

from app.core.config import settings
from app.services.llm.provider import LLMProvider


class GeminiProvider(LLMProvider):
    """Google Gemini LLM Provider."""

    def __init__(
        self,
        model: str = "gemini-1.5-flash",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        api_key: Optional[str] = None,
        **kwargs: Any,
    ):
        """Initialize Gemini provider."""
        super().__init__(model=model, temperature=temperature, max_tokens=max_tokens, **kwargs)
        
        # Configure Gemini
        genai.configure(api_key=api_key or settings.google_api_key)
        
        # Create model
        self.model_instance = genai.GenerativeModel(
            model_name=self.model,
            generation_config={
                "temperature": self.temperature,
                "max_output_tokens": self.max_tokens,
            },
        )

    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Generate a response from Google Gemini."""
        # Format conversation
        formatted_messages = []
        
        # Add system prompt as first user message if provided
        if system_prompt:
            formatted_messages.append({
                "role": "user",
                "parts": [system_prompt]
            })
            formatted_messages.append({
                "role": "model",
                "parts": ["Understood. I'll follow these instructions."]
            })

        # Convert messages to Gemini format
        for msg in messages:
            role = "model" if msg["role"] == "assistant" else "user"
            formatted_messages.append({
                "role": role,
                "parts": [msg["content"]]
            })

        try:
            # Generate response
            chat = self.model_instance.start_chat(history=formatted_messages[:-1])
            response = await chat.send_message_async(formatted_messages[-1]["parts"][0])
            
            result = {
                "content": response.text,
                "role": "assistant",
                "tool_calls": [],
                "finish_reason": "stop",
                "usage": {
                    "prompt_tokens": 0,  # Gemini doesn't provide token counts easily
                    "completion_tokens": 0,
                    "total_tokens": 0,
                },
            }

            return result

        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")

    async def generate_stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Generate a streaming response from Google Gemini."""
        # Format conversation
        formatted_messages = []
        
        # Add system prompt if provided
        if system_prompt:
            formatted_messages.append({
                "role": "user",
                "parts": [system_prompt]
            })
            formatted_messages.append({
                "role": "model",
                "parts": ["Understood. I'll follow these instructions."]
            })

        # Convert messages to Gemini format
        for msg in messages:
            role = "model" if msg["role"] == "assistant" else "user"
            formatted_messages.append({
                "role": role,
                "parts": [msg["content"]]
            })

        try:
            # Generate streaming response
            chat = self.model_instance.start_chat(history=formatted_messages[:-1])
            response = await chat.send_message_async(
                formatted_messages[-1]["parts"][0],
                stream=True
            )
            
            async for chunk in response:
                if chunk.text:
                    yield chunk.text

        except Exception as e:
            raise Exception(f"Gemini streaming error: {str(e)}")

    def get_token_count(self, text: str) -> int:
        """Get approximate token count for text."""
        # Rough approximation: ~4 characters per token
        return len(text) // 4

