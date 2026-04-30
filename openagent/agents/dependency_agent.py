"""
Dependency & Impact Analyzer: What depends on what, impact of changes.
"""

import json
from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent


class DependencyAgent(BaseAgent):
    """
    Analyzes dependencies and change impact.
    """
    
    SYSTEM_PROMPT = """You are a systems architect analyzing dependencies and impact.

For each component:
1. **What depends on it?** (dependents)
2. **What does it depend on?** (dependencies)
3. **Change impact**: If this changes, what breaks?
4. **Ripple effects**: Indirect dependencies
5. **Critical paths**: Most fragile dependency chains

Provide dependency map with impact analysis.
Focus on: which components are "load-bearing"?"""
    
    def __init__(self, llm_adapter=None, model="google/gemini-2.0-flash-001"):
        super().__init__(
            name="dependency_analyzer",
            description="Analyzes dependencies and change impact",
            system_prompt=self.SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> Any:
        """Required implementation for BaseAgent."""
        code_structure = kwargs.get("code_structure", {})
        agent_list = kwargs.get("agent_list", [])
        model_list = kwargs.get("model_list", [])
        return self.analyze_dependencies(code_structure, agent_list, model_list)

    def analyze_dependencies(
        self,
        code_structure: Dict[str, Any],
        agent_list: List[str],
        model_list: List[str],
    ) -> Dict[str, Any]:
        """
        Analyze dependencies and impact.
        """
        
        struct_str = json.dumps(code_structure, indent=2)
        agents_str = json.dumps(agent_list, indent=2)
        models_str = json.dumps(model_list, indent=2)
        
        # Safeguard: Aggressive truncation
        if len(struct_str) > 10000:
            struct_str = struct_str[:10000] + "\n... [truncated]"
        if len(agents_str) > 5000:
            agents_str = agents_str[:5000] + "\n... [truncated]"
        if len(models_str) > 5000:
            models_str = models_str[:5000] + "\n... [truncated]"

        prompt = f"""
System Components:

Agents:
{agents_str}

Models:
{models_str}

Structure:
{struct_str}

Provide dependency analysis:

1. **Critical Components** (high dependents)
   - Which components are "load-bearing"?
   - Which have most dependents?
   - Which would cause cascading failures if broken?

2. **Fragile Chains** (risky dependency paths)
   - Longest dependency chains
   - Circular dependencies (if any)
   - Single points of failure

3. **Change Impact Map**
   - For each agent/model, estimate blast radius if changed
   - What would break?
   - How many files affected?

4. **Decoupling Opportunities**
   - Where is coupling unnecessary?
   - What could be abstracted?
   - What should have a boundary?

5. **Integration Points**
   - How do agents communicate?
   - How do models flow through system?
   - Where are the interfaces?

Format as JSON with dependency map."""
        
        response = self._generate(
            prompt=prompt,
            temperature=0.3,
            max_tokens=3000,
        )
        
        try:
            text = response.get("text", "{}")
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            analysis = json.loads(text)
            return analysis
        except:
            return {"analysis": response.get("text", ""), "error": "Failed to parse JSON response"}
