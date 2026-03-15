"""
Code Quality Analyzer: Metrics, patterns, health assessment.
"""

import json
from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent


class CodeQualityAgent(BaseAgent):
    """
    Analyzes code quality metrics and patterns.
    """
    
    SYSTEM_PROMPT = """You are a code quality expert analyzing Python codebases.

Assess:
1. **Code Density**: Lines of code, complexity per module
2. **Testing**: Test coverage estimate, test/code ratio
3. **Dependencies**: Internal coupling, external dependencies
4. **Patterns**: Repeated code, anti-patterns, design quality
5. **Maintainability**: Documentation density, code clarity

Provide metrics and specific examples.
Focus on actionable insights, not judgment."""
    
    def __init__(self, llm_adapter=None, model="deepseek/deepseek-chat"):
        super().__init__(
            name="code_quality",
            description="Analyzes code quality metrics and patterns",
            system_prompt=self.SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> Any:
        """Required implementation for BaseAgent."""
        code_inventory = kwargs.get("code_inventory", {})
        repo_structure = kwargs.get("repo_structure", {})
        return self.analyze_code_quality(code_inventory, repo_structure)

    def analyze_code_quality(
        self,
        code_inventory: Dict[str, Any],
        repo_structure: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Analyze code quality based on inventory and structure.
        """
        
        struct_str = json.dumps(repo_structure, indent=2)
        inv_str = json.dumps(code_inventory, indent=2)
        
        # Safeguard: Truncate if too large (approx 40k chars each)
        if len(struct_str) > 40000:
            struct_str = struct_str[:40000] + "\n... [truncated due to size]"
        if len(inv_str) > 40000:
            inv_str = inv_str[:40000] + "\n... [truncated due to size]"

        prompt = f"""
Analyze the following codebase:

Structure:
{struct_str}

Code Inventory:
{inv_str}

Provide assessment across these dimensions:

1. **Complexity & Density**
   - Overall code volume
   - Complexity per module (estimate)
   - Largest/smallest modules
   - Hot spots (high complexity areas)

2. **Testing Assessment**
   - Estimated test coverage % (from file ratios)
   - Testing gaps (untested areas)
   - Test quality (unit vs integration balance)

3. **Dependency Analysis**
   - Internal coupling (module interdependencies)
   - External dependency load
   - Circular dependencies (if any)
   - Dependency isolation

4. **Pattern Assessment**
   - Code reuse (duplications, patterns)
   - Anti-patterns identified
   - Design consistency
   - Architecture alignment

5. **Maintainability Score**
   - Documentation density
   - Code clarity
   - Naming conventions
   - Change complexity (estimated impact of modifications)

Provide SPECIFIC examples from the codebase.
Format as JSON with metrics and insights."""
        
        response = self._generate(
            prompt=prompt,
            temperature=0.3,
            max_tokens=3000,
        )
        
        try:
            # Try to extract JSON if it's wrapped in markdown
            text = response.get("text", "{}")
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            metrics = json.loads(text)
            return metrics
        except:
            return {"analysis": response.get("text", ""), "error": "Failed to parse JSON response"}
