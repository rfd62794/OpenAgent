"""
OpenRouter LLM Adapter for Google ADK.

Enables ADK agents to route model calls through OpenRouter,
supporting any model available on the OpenRouter platform.
"""

import os
from typing import Any, Optional
from pydantic import BaseModel
import openrouter
# Note: GenerativeModel is from google.genai which ADK uses under the hood for Gemini
# but for this adapter we are creating a compatible interface.

class OpenRouterLLMAdapter:
    """
    Custom LLM adapter that bridges Google ADK with OpenRouter.
    
    Usage:
        adapter = OpenRouterLLMAdapter(
            api_key="sk-or-...",
            model="openai/gpt-4-turbo"
        )
        response = adapter.generate(prompt="...", tools=[...])
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "openai/gpt-4-turbo",
        base_url: str = "https://openrouter.ai/api/v1"
    ):
        """
        Initialize OpenRouter adapter.
        
        Args:
            api_key: OpenRouter API key (defaults to OPENROUTER_API_KEY env var)
            model: Model identifier (e.g., "openai/gpt-4-turbo", "google/gemini-2.0-flash")
            base_url: OpenRouter API endpoint
        """
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables")
        
        self.model = model
        self.base_url = base_url
        self.client = openrouter.Client(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        tools: Optional[list] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs
    ) -> dict[str, Any]:
        """
        Generate a response using OpenRouter.
        
        Args:
            prompt: User prompt
            system_prompt: System context
            tools: List of tool definitions (ADK-compatible)
            temperature: Model temperature (0.0-1.0)
            max_tokens: Maximum tokens in response
            **kwargs: Additional OpenRouter parameters
        
        Returns:
            dict with 'text' and 'tool_calls' keys (ADK-compatible)
        """
        messages = []
        
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        # Build tool definitions for OpenRouter
        tool_definitions = None
        if tools:
            tool_definitions = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.get("name", ""),
                        "description": tool.get("description", ""),
                        "parameters": tool.get("parameters", {})
                    }
                }
                for tool in tools
            ]
        
        # Call OpenRouter
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            tools=tool_definitions,
            **kwargs
        )
        
        # Parse response (ADK-compatible format)
        return {
            "text": response.choices[0].message.content,
            "tool_calls": self._extract_tool_calls(response),
            "model": self.model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens
            }
        }
    
    def _extract_tool_calls(self, response: Any) -> list[dict]:
        """Extract tool calls from OpenRouter response."""
        tool_calls = []
        if hasattr(response.choices[0].message, 'tool_calls') and response.choices[0].message.tool_calls:
            for tool_call in response.choices[0].message.tool_calls:
                tool_calls.append({
                    "id": tool_call.id,
                    "name": tool_call.function.name,
                    "arguments": tool_call.function.arguments
                })
        return tool_calls


# Factory function for ADK integration
def create_openrouter_model(
    model: str = "openai/gpt-4-turbo",
    api_key: Optional[str] = None
) -> OpenRouterLLMAdapter:
    """
    Factory function to create an OpenRouter adapter.
    
    Usage in ADK:
        from src.orchestration.openrouter_llm import create_openrouter_model
        
        auditor = adk.Agent(
            name="auditor",
            model=create_openrouter_model("openai/gpt-4-turbo"),
            system_prompt="You are a code auditor..."
        )
    """
    return OpenRouterLLMAdapter(api_key=api_key, model=model)
