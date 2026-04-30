"""
Opportunity Finder: Quick wins, high-impact improvements, priority ranking.
"""

import json
from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent


class OpportunityAgent(BaseAgent):
    """
    Identifies concrete opportunities ranked by impact/effort.
    """
    
    SYSTEM_PROMPT = """You are a product strategist identifying improvement opportunities.

For each opportunity:
1. **What**: Specific, concrete improvement
2. **Why**: Business/technical impact
3. **Effort**: T-shirt size (XS, S, M, L, XL)
4. **Impact**: High/Medium/Low
5. **Priority**: Calculated from Impact/Effort
6. **Blockers**: What must happen first?

Rank by: High Impact + Low Effort first (Quick Wins)

Format as actionable recommendations, not abstract ideas."""
    
    def __init__(self, llm_adapter=None, model="deepseek/deepseek-chat"):
        super().__init__(
            name="opportunity_finder",
            description="Identifies ranked improvement opportunities",
            system_prompt=self.SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> Any:
        """Required implementation for BaseAgent."""
        gaps = kwargs.get("gaps", [])
        code_metrics = kwargs.get("code_metrics", {})
        dependency_risks = kwargs.get("dependency_risks", [])
        return self.find_opportunities(gaps, code_metrics, dependency_risks)

    def find_opportunities(
        self,
        gaps: List[str],
        code_metrics: Dict[str, Any],
        dependency_risks: List[str],
    ) -> List[Dict[str, Any]]:
        """
        Identify opportunities ranked by impact/effort.
        """
        
        prompt = f"""
Identified Gaps:
{json.dumps(gaps, indent=2)}

Code Metrics:
{json.dumps(code_metrics, indent=2)}

Dependency Risks:
{json.dumps(dependency_risks, indent=2)}

Identify 10-15 concrete opportunities:

For each:
1. **Title**: One-line improvement
2. **Description**: 2-3 sentences explaining what and why
3. **Effort**: XS/S/M/L/XL
4. **Impact**: High/Medium/Low on system health
5. **Priority Score**: (Impact points / Effort points) - rank by this
6. **What it enables**: What becomes possible after this?
7. **Blockers**: What must happen first?
8. **How to know it's done**: Success criteria

EXAMPLES:
- Add integration tests (Medium effort, High impact, unblocks refactoring)
- Remove legacy git_gate (Small effort, High impact, reduces coupling)
- Document agent contracts (Small effort, Medium impact, reduces confusion)

Return as JSON array sorted by priority (highest first)."""
        
        response = self._generate(
            prompt=prompt,
            temperature=0.3,
            max_tokens=4000,
        )
        
        try:
            text = response.get("text", "[]")
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            opportunities = json.loads(text)
            return opportunities
        except:
            return []
