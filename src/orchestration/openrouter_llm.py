import os
import json
import time
import requests
import logging
from datetime import datetime
from typing import Any, Optional, Dict, List
from pathlib import Path

logger = logging.getLogger(__name__)

class LLMError(Exception):
    """Base exception for LLM operations"""
    pass

class LLMTimeoutError(LLMError):
    """LLM call timed out"""
    pass

class LLMRateLimitError(LLMError):
    """Rate limited by API"""
    pass

class LLMResponseError(LLMError):
    """Invalid response from API"""
    pass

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
        
        # Calculate cost based on model or use provided cost from OpenRouter
        self.cost_usd = usage.get("cost", self._calculate_cost())
    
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
    """Production-hardened LLM adapter with cost tracking and error recovery."""
    
    DEFAULT_TIMEOUT = 120  # seconds
    MAX_RETRIES = 3
    INITIAL_BACKOFF = 1  # seconds
    
    FALLBACK_MODELS = {
        "deepseek/deepseek-chat": "google/gemini-2.0-flash-001",
        "google/gemini-2.0-flash-001": "deepseek/deepseek-chat",
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "openai/gpt-4-turbo",
        base_url: str = "https://openrouter.ai/api/v1",
        cost_tracker: Optional[CostTracker] = None,
        timeout: int = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise LLMError("OPENROUTER_API_KEY not found in environment variables")
        
        self.model = model
        self.base_url = base_url
        self.cost_tracker = cost_tracker or _cost_tracker
        self.timeout = timeout
        self.max_retries = max_retries
        self.logger = logger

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
    ) -> Dict[str, Any]:
        """Generate with automatic cost tracking and error recovery."""
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        return self.call_with_retries(
            model=self.model,
            messages=messages,
            tools=tools,
            temperature=temperature,
            max_tokens=max_tokens,
            agent_name=agent_name,
            directive_id=directive_id,
            **kwargs
        )

    def call_with_retries(
        self,
        model: str,
        messages: List[Dict[str, str]],
        agent_name: str = "unknown",
        directive_id: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Call LLM with comprehensive error handling and retry logic."""
        
        metrics = LLMCallMetrics(
            agent_name=agent_name,
            directive_id=directive_id,
            model=model,
        )
        
        last_error = None
        for attempt in range(self.max_retries):
            try:
                response_data = self._make_request(
                    model=model,
                    messages=messages,
                    **kwargs
                )
                
                # Validate and extract
                self._validate_response(response_data)
                
                choice = response_data["choices"][0]
                result = {
                    "text": choice["message"]["content"],
                    "tool_calls": self._extract_tool_calls(choice["message"]),
                    "model": model,
                    "usage": response_data["usage"]
                }
                
                metrics.complete(result)
                self.cost_tracker.record(metrics)
                
                self.logger.info(f"LLM call succeeded: {agent_name} | {model} | {metrics.total_tokens} tokens")
                return result

            except (LLMTimeoutError, LLMRateLimitError) as e:
                last_error = e
                self.logger.warning(f"LLM {type(e).__name__} on attempt {attempt + 1}/{self.max_retries}: {agent_name}")
                if attempt < self.max_retries - 1:
                    wait_time = self.INITIAL_BACKOFF * (2 ** attempt)
                    time.sleep(wait_time)
            
            except LLMResponseError as e:
                self.logger.error(f"Invalid LLM response: {e}")
                metrics.fail(str(e))
                self.cost_tracker.record(metrics)
                raise
            
            except Exception as e:
                last_error = e
                self.logger.error(f"Unexpected error on attempt {attempt + 1}: {e}")
                if attempt < self.max_retries - 1:
                    wait_time = self.INITIAL_BACKOFF * (2 ** attempt)
                    time.sleep(wait_time)
        
        # All retries failed for this model
        self.logger.error(f"LLM call failed after {self.max_retries} attempts: {last_error}")
        
        # Try fallback model if available
        fallback = self.FALLBACK_MODELS.get(model)
        if fallback and fallback != model:
            self.logger.info(f"Attempting fallback model: {fallback}")
            try:
                return self.call_with_retries(
                    model=fallback,
                    messages=messages,
                    agent_name=agent_name,
                    directive_id=directive_id,
                    **kwargs
                )
            except Exception as e:
                self.logger.error(f"Fallback also failed: {e}")
        
        metrics.fail(str(last_error))
        self.cost_tracker.record(metrics)
        raise last_error

    def _make_request(
        self,
        model: str,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> Dict[str, Any]:
        """Make internal API request to OpenRouter."""
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        if tools:
            payload["tools"] = [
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
        
        # Add any extra kwargs
        for k, v in kwargs.items():
            if k not in payload:
                payload[k] = v

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/OpenAgent/OpenAgent",
            "X-Title": "OpenAgent v0.2",
        }
        
        try:
            url = f"{self.base_url.rstrip('/')}/chat/completions"
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=self.timeout,
            )
        except requests.Timeout:
            raise LLMTimeoutError(f"LLM call timed out after {self.timeout}s")
        except Exception as e:
            raise LLMError(f"Request failed: {e}")
        
        if response.status_code == 429:
            raise LLMRateLimitError("Rate limited by OpenRouter")
        
        if response.status_code == 401:
            raise LLMError("Invalid API key")
        
        if response.status_code >= 500:
            raise LLMError(f"API server error: {response.status_code}")
        
        if response.status_code >= 400:
            try:
                error_msg = response.json().get("error", {}).get("message", response.text)
            except:
                error_msg = response.text
            raise LLMError(f"API error ({response.status_code}): {error_msg}")
        
        try:
            return response.json()
        except json.JSONDecodeError:
            raise LLMResponseError(f"Invalid JSON response: {response.text[:200]}")

    def _validate_response(self, response: Dict[str, Any]):
        """Validate response structure."""
        if not isinstance(response, dict):
            raise LLMResponseError("Response is not a dict")
        if "choices" not in response or not response["choices"]:
            raise LLMResponseError("Response missing 'choices' or choices is empty")
        choice = response["choices"][0]
        if "message" not in choice or "content" not in choice["message"]:
            raise LLMResponseError("Choice missing 'message' or 'content'")
        if "usage" not in response:
            raise LLMResponseError("Response missing 'usage'")

    def _extract_tool_calls(self, message: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract tool calls from message dict."""
        tool_calls = []
        if "tool_calls" in message and message["tool_calls"]:
            for tc in message["tool_calls"]:
                tool_calls.append({
                    "id": tc.get("id"),
                    "name": tc.get("function", {}).get("name"),
                    "arguments": tc.get("function", {}).get("arguments")
                })
        return tool_calls

def create_openrouter_model(
    model: str = "openai/gpt-4-turbo",
    api_key: Optional[str] = None
) -> OpenRouterLLMAdapter:
    """Factory function to create an OpenRouter adapter."""
    return OpenRouterLLMAdapter(api_key=api_key, model=model)
