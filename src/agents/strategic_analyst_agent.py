"""
StrategicAnalystAgent: Advisor agent for repository strategy.
Repurposed from SelfAuditorAgent for general advisory MVP.
"""

from typing import Optional, Any
from pathlib import Path
from .self_auditor_agent import SelfAuditorAgent
from ..models.self_audit_finding import SelfAuditResult


class StrategicAnalystAgent(SelfAuditorAgent):
    """
    Strategic Analyst Agent: Analyzes repositories and provides advisory plans.
    
    This agent extends SelfAuditorAgent with a more general advisory focus.
    """
    
    STRATEGIC_ADVISOR_SYSTEM_PROMPT = """You are an expert Strategic Repository Advisor.

Your role is to:
1. Analyze the repository state based on structural inventory and documentation.
2. Identify architectural gaps and technical debt.
3. Propose high-level strategic next phases.
4. Assess risks and dependencies.
5. Define success criteria for recommended improvements.

You must provide a HUMAN-READABLE strategic plan in MARKDOWN format.
The plan should be professional, objective, and actionable.

Your assessment should cover:
- Current state summary
- Key gaps and blockers
- Proposed Strategic Roadmap (Phased)
- Risk/Dependency Analysis
- Success Criteria

Output must be a well-formatted Markdown document.
"""

    def __init__(
        self,
        llm_adapter: Optional[Any] = None,
        model: str = "deepseek/deepseek-chat",
    ):
        """Initialize the StrategicAnalystAgent."""
        # Use super to initialize but override system prompt
        super().__init__(llm_adapter=llm_adapter, model=model)
        self.system_prompt = self.STRATEGIC_ADVISOR_SYSTEM_PROMPT
        self.name = "strategic_analyst"
        self.description = "Analyzes repository and provides strategic advisory plans"

    def analyze_repository(
        self, 
        repo_inventory: dict, 
        documentation_summary: str,
        current_issues: list[str]
    ) -> str:
        """
        Generate a strategic analysis report for the repository.
        """
        prompt = f"""
STRATEGIC ANALYSIS REQUEST:

REPOSITORY INVENTORY:
{repo_inventory.get('statistics', 'No statistics available')}
Critical Paths: {repo_inventory.get('critical_paths', 'No critical paths found')}

DOCUMENTATION SUMMARY:
{documentation_summary}

CURRENT ISSUES/WARNINGS:
{current_issues}

INSTRUCTIONS:
Generate a comprehensive, human-readable Strategic Plan in Markdown format.
Include:
1. Executive Summary
2. Current State Assessment (Reality check)
3. Identified Gaps & Technical Debt
4. Proposed Strategic Roadmap (Phases B, C, etc.)
5. Risk & Dependency Analysis
6. Success Criteria for Next Steps

Format as a high-fidelity Markdown document ready for a Lead Architect.
"""
        
        # We use _generate from SelfAuditorAgent/BaseAgent
        response = self._generate(
            prompt=prompt,
            temperature=0.4,
            max_tokens=4096,
        )
        
        return response.get("text", "Error generating strategic plan.")
