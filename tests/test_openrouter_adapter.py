"""Integration test for OpenRouter LLM adapter."""

import os
import pytest
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter


def test_openrouter_adapter_initialization():
    """Test that the adapter initializes with valid API key."""
    # Note: We'll mock the environment or skip if not set
    api_key = os.getenv("OPENROUTER_API_KEY", "sk-or-test-key")
    
    adapter = OpenRouterLLMAdapter(api_key=api_key)
    assert adapter.model == "openai/gpt-4-turbo"
    assert adapter.api_key == api_key


def test_openrouter_simple_prompt():
    """Test simple prompt generation via OpenRouter."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        pytest.skip("OPENROUTER_API_KEY not set")
    
    adapter = OpenRouterLLMAdapter(api_key=api_key)
    
    response = adapter.generate(
        prompt="Say 'Hello, OpenRouter!' and nothing else.",
        max_tokens=50
    )
    
    assert "text" in response
    assert "Hello" in response["text"] or "hello" in response["text"].lower()
    assert "model" in response
    assert "usage" in response


def test_openrouter_model_switching():
    """Test switching between different OpenRouter models."""
    api_key = os.getenv("OPENROUTER_API_KEY", "sk-or-test-key")
    
    # Test with GPT-4
    gpt4_adapter = OpenRouterLLMAdapter(
        api_key=api_key,
        model="openai/gpt-4-turbo"
    )
    assert gpt4_adapter.model == "openai/gpt-4-turbo"
    
    # Test with Gemini
    gemini_adapter = OpenRouterLLMAdapter(
        api_key=api_key,
        model="google/gemini-2.0-flash"
    )
    assert gemini_adapter.model == "google/gemini-2.0-flash"
