"""LLM Provider Factory."""

from typing import Any, Optional

from app.services.llm.provider import LLMProvider
from app.services.llm.openai_provider import OpenAIProvider
from app.services.llm.anthropic_provider import AnthropicProvider
from app.services.llm.gemini_provider import GeminiProvider


def get_llm_provider(
    provider: str,
    model: str,
    temperature: float = 0.7,
    max_tokens: int = 2000,
    api_key: Optional[str] = None,
    **kwargs: Any,
) -> LLMProvider:
    """Get LLM provider instance based on provider name.

    Args:
        provider: Provider name ('openai', 'anthropic', or 'gemini')
        model: Model identifier
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        api_key: Optional API key override
        **kwargs: Additional provider-specific arguments

    Returns:
        LLMProvider instance

    Raises:
        ValueError: If provider is not supported
    """
    provider = provider.lower()

    if provider == "openai":
        return OpenAIProvider(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            **kwargs,
        )
    elif provider == "anthropic":
        return AnthropicProvider(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            **kwargs,
        )
    elif provider == "gemini":
        return GeminiProvider(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            **kwargs,
        )
    else:
        raise ValueError(
            f"Unsupported provider: {provider}. "
            f"Supported providers: openai, anthropic, gemini"
        )

