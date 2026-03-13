from typing import Any, Optional
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter

class BaseAgent:
    """Base class for all ADK-based agents in OpenAgent."""
    
    def __init__(
        self, 
        name: str, 
        model: OpenRouterLLMAdapter, 
        system_prompt: str,
        description: Optional[str] = None
    ):
        self.name = name
        self.model = model
        self.system_prompt = system_prompt
        self.description = description

    def query(self, prompt: str, **kwargs) -> dict[str, Any]:
        """Query the underlying LLM with the agent's context."""
        return self.model.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
            **kwargs
        )
