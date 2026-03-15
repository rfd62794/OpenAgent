import os
import json
import time
from datetime import datetime
from typing import Any, Optional, Dict, List
from pathlib import Path
from openai import OpenAI

class LLMCallMetrics:
    """Tracks metrics for a single LLM call"""
    
    def __init__(
        self,
        agent_name: str,
        directive_id: Optional[str] = None,
        model: str = "",
    ):
        self.agent_name = agent_name
        self.directive_id = directive_id or "unknown"
        self.model = model
        self.timestamp = datetime.utcnow().isoformat()
        self.start_time = time.time()
        self.input_tokens = 0
        self.output_tokens = 0
        self.total_tokens = 0
        self.cost_usd = 0.0
        self.latency_seconds = 0.0
        self.status = "pending"
        self.error = None
    
    def complete(self, response_data: Dict[str, Any]):
        """Record completion with response metrics"""
        self.latency_seconds = time.time() - self.start_time
        self.status = "success"
        
        # Extract usage data
        usage = response_data.get("usage", {})
        self.input_tokens = usage.get("prompt_tokens", 0)
        self.output_tokens = usage.get("completion_tokens", 0)
        self.total_tokens = self.input_tokens + self.output_tokens
        
        # Calculate cost based on model
        self.cost_usd = self._calculate_cost()
    
    def fail(self, error: str):
        """Record failure"""
        self.status = "failed"
        self.error = error
        self.latency_seconds = time.time() - self.start_time
    
    def _calculate_cost(self) -> float:
        """Calculate USD cost based on model and tokens"""
        
        # OpenRouter pricing (typical rates)
        pricing = {
            "deepseek/deepseek-chat": {"input": 0.00000014, "output": 0.00000014},
            "google/gemini-2.0-flash-001": {"input": 0.000000075, "output": 0.0000003},
            "anthropic/claude-3.5-sonnet": {"input": 0.000003, "output": 0.000015},
            "meta-llama/llama-3-70b-instruct": {"input": 0.00000035, "output": 0.0000015},
            "openai/gpt-4-turbo": {"input": 0.00001, "output": 0.00003},
        }
        
        rates = pricing.get(self.model, pricing["deepseek/deepseek-chat"])
        
        input_cost = self.input_tokens * rates["input"]
        output_cost = self.output_tokens * rates["output"]
        
        return input_cost + output_cost
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging"""
        return {
            "timestamp": self.timestamp,
            "agent": self.agent_name,
            "directive": self.directive_id,
            "model": self.model,
            "status": self.status,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "cost_usd": round(self.cost_usd, 6),
            "latency_seconds": round(self.latency_seconds, 2),
            "error": self.error,
        }


class CostTracker:
    """Tracks cumulative costs"""
    
    def __init__(self, log_file: str = "logs/cost_tracking.jsonl"):
        self.log_file = Path(log_file)
        # Ensure directory exists but don't fail if we can't create it immediately
        try:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
        except:
            pass
            
        self.total_cost = 0.0
        self.total_tokens = 0
        self._load_existing()
    
    def _load_existing(self):
        """Load existing cost data"""
        if self.log_file.exists():
            try:
                for line in self.log_file.read_text().split("\n"):
                    if line.strip():
                        try:
                            data = json.loads(line)
                            if data.get("status") == "success":
                                self.total_cost += data.get("cost_usd", 0)
                                self.total_tokens += data.get("total_tokens", 0)
                        except:
                            pass
            except:
                pass
    
    def record(self, metrics: LLMCallMetrics):
        """Record a call"""
        if metrics.status == "success":
            self.total_cost += metrics.cost_usd
            self.total_tokens += metrics.total_tokens
        
        # Write to log
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(metrics.to_dict()) + "\n")
        except:
            pass
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics"""
        # We need to re-read to get fresh summary across possible multiple instances or processes
        total_cost = 0.0
        total_tokens = 0
        success_count = 0
        failed_count = 0
        by_agent = {}
        by_model = {}
        
        if self.log_file.exists():
            try:
                for line in self.log_file.read_text().split("\n"):
                    if not line.strip(): continue
                    try:
                        data = json.loads(line)
                        if data.get("status") == "success":
                            success_count += 1
                            cost = data.get("cost_usd", 0)
                            tokens = data.get("total_tokens", 0)
                            total_cost += cost
                            total_tokens += tokens
                            
                            agent = data.get("agent", "unknown")
                            if agent not in by_agent:
                                by_agent[agent] = {"calls": 0, "cost": 0, "tokens": 0}
                            by_agent[agent]["calls"] += 1
                            by_agent[agent]["cost"] += cost
                            by_agent[agent]["tokens"] += tokens
                            
                            model = data.get("model", "unknown")
                            if model not in by_model:
                                by_model[model] = {"calls": 0, "cost": 0, "tokens": 0}
                            by_model[model]["calls"] += 1
                            by_model[model]["cost"] += cost
                            by_model[model]["tokens"] += tokens
                        else:
                            failed_count += 1
                    except:
                        pass
            except:
                pass
        
        return {
            "total_cost_usd": round(total_cost, 4),
            "total_tokens": total_tokens,
            "total_calls": success_count,
            "failed_calls": failed_count,
            "by_agent": by_agent,
            "by_model": by_model,
            "cost_per_call_avg": round(total_cost / max(success_count, 1), 6),
        }


# Global tracker instance
_cost_tracker = CostTracker()


class OpenRouterLLMAdapter:
    """
    Enhanced LLM adapter with cost tracking and observability.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "openai/gpt-4-turbo",
        base_url: str = "https://openrouter.ai/api/v1",
        cost_tracker: Optional[CostTracker] = None
    ):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables")
        
        self.model = model
        self.base_url = base_url
        self.cost_tracker = cost_tracker or _cost_tracker
        
        extra_headers = {
            "HTTP-Referer": "https://github.com/OpenAgent/OpenAgent",
            "X-Title": "OpenAgent v0.2",
        }
        
        self.client = OpenAI(
            api_key=self.api_key.strip() if self.api_key else None,
            base_url=self.base_url,
            default_headers=extra_headers
        )
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        tools: Optional[list] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        agent_name: str = "unknown",
        directive_id: Optional[str] = None,
        **kwargs
    ) -> dict[str, Any]:
        """
        Generate with automatic cost tracking.
        """
        metrics = LLMCallMetrics(
            agent_name=agent_name,
            directive_id=directive_id,
            model=self.model,
        )
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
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
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                tools=tool_definitions,
                **kwargs
            )
            
            # DEBUG: Show raw response structure
            print("\nDEBUG: Full OpenRouter Response:")
            try:
                # Convert the response object to a dict for printing
                resp_json = response.model_dump()
                print(json.dumps(resp_json, indent=2))
            except Exception as e:
                print(f"DEBUG: Could not dump response to JSON: {e}")
                print(f"DEBUG: Raw response object: {response}")
            
            choice = response.choices[0]
            result = {
                "text": choice.message.content,
                "tool_calls": self._extract_tool_calls(choice.message),
                "model": self.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens
                }
            }
            
            metrics.complete(result)
            self.cost_tracker.record(metrics)
            
            return result
            
        except Exception as e:
            metrics.fail(str(e))
            self.cost_tracker.record(metrics)
            raise
    
    def _extract_tool_calls(self, message: Any) -> list[dict]:
        """Extract tool calls from OpenAI response message."""
        tool_calls = []
        if hasattr(message, 'tool_calls') and message.tool_calls:
            for tool_call in message.tool_calls:
                tool_calls.append({
                    "id": tool_call.id,
                    "name": tool_call.function.name,
                    "arguments": tool_call.function.arguments
                })
        return tool_calls

def create_openrouter_model(
    model: str = "openai/gpt-4-turbo",
    api_key: Optional[str] = None
) -> OpenRouterLLMAdapter:
    """Factory function to create an OpenRouter adapter."""
    return OpenRouterLLMAdapter(api_key=api_key, model=model)
