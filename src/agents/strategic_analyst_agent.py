"""
StrategicAnalystAgent: Advanced advisor agent orchestrating deep analysis.
"""

import json
from typing import Optional, Any, Dict, List
from .base_agent import BaseAgent
from .code_quality_agent import CodeQualityAgent
from .dependency_agent import DependencyAgent
from .opportunity_agent import OpportunityAgent


class StrategicAnalystAgent(BaseAgent):
    """
    Orchestrates analysis from specialized agents into a coherent strategic plan.
    """
    
    SYSTEM_PROMPT = """You are an expert Strategic Repository Advisor synthesizing deep technical analysis.

Your role is to:
1. Orchestrate specialized analysis from Code Quality, Dependency, and Opportunity agents.
2. Formulate a high-level executive summary of repository health.
3. Define tactical and strategic priorities (Quick Wins vs. Long-term Stabilization).
4. Map system risks and load-bearing components.
5. Provide a phased, actionable roadmap for system evolution.

Output must be a high-fidelity Markdown document tailored for a Lead Architect or CTO."""

    def __init__(
        self, 
        llm_adapter: Optional[Any] = None, 
        model: str = "deepseek/deepseek-chat"
    ):
        super().__init__(
            name="strategic_analyst",
            description="Synthesizes analysis from specialized agents into a strategic plan",
            system_prompt=self.SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
        self.code_quality_agent = CodeQualityAgent(llm_adapter, model)
        self.dependency_agent = DependencyAgent(llm_adapter, model)
        self.opportunity_agent = OpportunityAgent(llm_adapter, model)

    def execute(self, **kwargs) -> Any:
        """BaseAgent implementation - triggers the comprehensive plan generation."""
        return self.generate_comprehensive_plan(
            repo_inventory=kwargs.get("repo_inventory", {}),
            documentation=kwargs.get("documentation", {}),
            user_context=kwargs.get("user_context")
        )

    def generate_comprehensive_plan(
        self,
        repo_inventory: Dict[str, Any],
        documentation: Dict[str, Any] = None,
        user_context: Optional[str] = None,
    ) -> str:
        """
        Comprehensive analysis pipeline.
        
        1. Code Quality Analysis
        2. Dependency Analysis
        3. Opportunity Identification
        4. Synthesis into Strategic Plan
        """
        
        # Phase 1: Code Quality
        print("📊 Analyzing code quality...")
        code_metrics = self.code_quality_agent.analyze_code_quality(
            repo_inventory.get("code_state", {}),
            repo_inventory.get("structure", {}),
        )
        
        # Phase 2: Dependencies
        print("🔗 Analyzing dependencies...")
        dependencies = self.dependency_agent.analyze_dependencies(
            repo_inventory.get("structure", {}),
            repo_inventory.get("code_state", {}).get("agent_files", []),
            repo_inventory.get("code_state", {}).get("model_files", []),
        )
        
        # Phase 3: Opportunities
        print("💡 Finding opportunities...")
        gaps = repo_inventory.get("issues", {}).get("warnings", [])
        # If gaps is empty, look in critical_paths missing
        if not gaps:
            for path, data in repo_inventory.get("critical_paths", {}).items():
                if not data.get("exists"):
                    gaps.append(f"Missing critical component: {path}")

        risks = dependencies.get("fragile_chains", [])
        
        opportunities = self.opportunity_agent.find_opportunities(
            gaps=gaps,
            code_metrics=code_metrics,
            dependency_risks=risks,
        )
        
        # Phase 4: Synthesis
        print("📋 Synthesizing strategic plan...")
        synthesis_prompt = f"""
Deep technical analysis results:

CODE QUALITY METRICS:
{json.dumps(code_metrics, indent=2)}

DEPENDENCY ANALYSIS:
{json.dumps(dependencies, indent=2)}

RANKED OPPORTUNITIES:
{json.dumps(opportunities[:10] if isinstance(opportunities, list) else opportunities, indent=2)}

USER CONTEXT:
{user_context or 'None provided'}

Generate a COMPREHENSIVE STRATEGIC PLAN that includes:

1. **Executive Summary** (2-3 sentences)
   - High-level health assessment.
   - Most critical priority.

2. **Current State Assessment** (with metrics)
   - Code quality score (derived from metrics).
   - Testing/Maintainability assessment.
   - Dependency health (coupling/fragility).
   - Technical debt inventory.

3. **Critical Path & Quick Wins**
   - Top 3-5 prioritized recommendations.
   - Effort/Impact rationale.
   - What they unlock.

4. **Phased Evolution Roadmap**
   - Phase 1: Foundation/Stabilization (Quick wins)
   - Phase 2: Modernization (Integration/Refactoring)
   - Phase 3: Enhancement (New scale/capabilities)

5. **Risk Analysis & Load-Bearing Components**
   - Critical dependencies and fragile chains.
   - Points of failure.
   - Mitigation strategies.

6. **Success Criteria**
   - Tangible markers of progress for each phase.

Format as structured, high-fidelity markdown. Be extremely specific to the analyzed codebase."""
        
        plan_response = self._generate(
            prompt=synthesis_prompt,
            temperature=0.4,
            max_tokens=6000,
        )
        
        return plan_response.get("text", "Error: Failed to synthesize strategic plan.")
