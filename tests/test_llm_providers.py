"""Tests for LLM providers."""

import pytest
from app.services.llm.factory import get_llm_provider


def test_get_openai_provider():
    """Test getting OpenAI provider."""
    provider = get_llm_provider("openai", "gpt-4o-mini")
    assert provider is not None
    assert provider.model == "gpt-4o-mini"


def test_get_anthropic_provider():
    """Test getting Anthropic provider."""
    provider = get_llm_provider("anthropic", "claude-3-5-sonnet-20241022")
    assert provider is not None
    assert provider.model == "claude-3-5-sonnet-20241022"


def test_get_gemini_provider():
    """Test getting Gemini provider."""
    provider = get_llm_provider("gemini", "gemini-1.5-flash")
    assert provider is not None
    assert provider.model == "gemini-1.5-flash"


def test_unsupported_provider():
    """Test error for unsupported provider."""
    with pytest.raises(ValueError):
        get_llm_provider("unsupported", "model")

