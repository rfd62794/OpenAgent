"""
Base Agent class for ADK integration.

All OpenAgent agents (Auditor, Coder, SelfAuditor) inherit from this.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional, List
from ..orchestration.openrouter_llm import OpenRouterLLMAdapter


class BaseAgent(ABC):
    """Abstract base class for OpenAgent agents."""
    
    def __init__(
        self,
        name: str,
        description: str,
        system_prompt: str,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "openai/gpt-4-turbo",
    ):
        """
        Initialize a base agent.
        
        Args:
            name: Agent name (e.g., "auditor", "coder")
            description: Agent description
            system_prompt: System prompt defining the agent's role
            llm_adapter: LLM adapter (if None, creates default OpenRouter adapter)
            model: Model identifier (e.g., "openai/gpt-4-turbo")
        """
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.model = model
        self.tools = []
        
        if llm_adapter is None:
            self.llm = OpenRouterLLMAdapter(model=model)
        else:
            self.llm = llm_adapter
    
    def register_tools(self, tools: List[Any]):
        """
        Register tools for this agent.
        
        Args:
            tools: List of tool functions or ADK tools.
        """
        self.tools.extend(tools)
    
    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """
        Execute the agent's primary task.
        
        Implementation varies by agent type.
        """
        pass
    
    def _generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        tools: Optional[List[dict]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        directive_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Helper method to call the LLM via OpenRouter.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt override
            tools: List of tool definitions
            temperature: Model temperature
            max_tokens: Max tokens in response
            directive_id: Optional identifier for the directive being executed
        
        Returns:
            dict with 'text', 'tool_calls', 'model', 'usage'
        """
        return self.llm.generate(
            prompt=prompt,
            system_prompt=system_prompt if system_prompt is not None else self.system_prompt,
            tools=tools,
            temperature=temperature,
            max_tokens=max_tokens,
            agent_name=self.name,
            directive_id=directive_id,
        )
