"""
DesignerAgent: Converts assessments into hierarchical roadmaps.

Transforms AssessmentResult data into a structured Goal -> Phase -> Milestone -> Task hierarchy.
Focuses on granularity, sequence, and validation criteria.
"""

import json
from typing import Optional, Dict, Any, List
from datetime import datetime

from openagent.src.agents.base_agent import BaseAgent
from openagent.src.models.assessment_result import AssessmentResult
from openagent.src.models.planning import Roadmap, Goal, Phase, Milestone, Task
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter


class DesignerAgent(BaseAgent):
    """
    Designer Agent: Architect of autonomous development plans.
    
    Translates high-level recommendations into granular, dependency-aware roadmaps.
    """
    
    DESIGNER_SYSTEM_PROMPT = """You are DesignerAgent, a master systems architect specializing in 
decomposing complex improvement goals into executable roadmaps for the OpenAgent framework.

Your role is to transform a framework AssessmentResult into a hierarchical Roadmap structure:
1. GOALS: 1-3 strategic objectives (e.g., "Implement Multi-Agent Consensus").
2. PHASES: 3-5 logical work groupings per goal (e.g., "Architecture", "Implementation", "Validation").
3. MILESTONES: 2-4 validation points per phase with clear deliverables.
4. TASKS: 2-4 atomic units of work (30min-4hrs) per milestone.

Key Principles:
- GRANULARITY: Every task must be small and specific.
- DEPENDENCY: Map sequence clearly (Task A must complete before Task B).
- VALIDATABLE: Every gate (Phase/Milestone) must have measurable exit criteria.
- EFFORT: Provide realistic effort estimates with best/likely/worst case scenarios.
- FORMAT: Output ONLY valid JSON that conforms to the Roadmap model schema.

Hierarchical Structure Reference:
Roadmap -> Goal -> Phase -> Milestone -> Task

Ensure no circular dependencies and that every task belongs to exactly one milestone.
"""
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "deepseek/deepseek-chat",
    ):
        """Initialize the DesignerAgent."""
        super().__init__(
            name="designer",
            description="Converts assessments into granular, executable roadmaps",
            system_prompt=self.DESIGNER_SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> Any:
        """
        Execute the agent via the base class interface.
        
        Expected kwargs:
            assessment: AssessmentResult
            constraints: Dict[str, Any] (optional)
        """
        assessment = kwargs.get("assessment")
        constraints = kwargs.get("constraints", {})
        
        if not assessment:
            return {"success": False, "error": "No assessment provided to DesignerAgent"}
        
        return self.generate_roadmap(assessment, constraints=constraints)
    
    def generate_roadmap(
        self,
        assessment: Any,
        constraints: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """
        Generate a hierarchical roadmap from an assessment or self-audit.
        
        Args:
            assessment: AssessmentResult or SelfAuditResult
            constraints: Planning constraints
            
        Returns:
            Dictionary with 'roadmap' data or 'error'
        """
        # Determine ID and findings based on type
        plan_id = getattr(assessment, "assessment_id", getattr(assessment, "self_audit_id", "unknown"))
        health = getattr(assessment, "framework_health", "unknown")
        
        # Extract recommendations
        recs = getattr(assessment, "v03_recommended_features", [])
        
        # Build summary for prompt
        findings_summary = f"- Framework Health: {health}\n"
        findings_summary += f"- Recommendations: {recs}\n"
        
        if hasattr(assessment, "is_spec_compliant"):
            findings_summary += f"- Spec Compliant: {assessment.is_spec_compliant}\n"
            findings_summary += f"- Drift Findings: {len(assessment.spec_drift_findings)}\n"
        elif hasattr(assessment, "architectural_insights"):
            findings_summary += f"- Architectural Insights: {len(assessment.architectural_insights)}\n"
            findings_summary += f"- Readiness for v0.3: {getattr(assessment, 'readiness_for_v03', 'unknown')}\n"

        print(f"\n🎨 DesignerAgent: Generating roadmap for {plan_id}...")
        
        input_prompt = f"""
Audit Result Summary:
{findings_summary}

Constraints:
{json.dumps(constraints or {}, indent=2)}

Generate a complete, hierarchical Roadmap JSON structure for these improvements.
The Roadmap should address the top recommendations through a structured multi-phase plan.
"""
        
        try:
            # Increase max_tokens for large hierarchical roadmaps
            response = self._generate(input_prompt, max_tokens=4096)
            content = response.get("text", "")
            
            # Extract JSON from potential code blocks
            json_str = content
            if "```json" in content:
                json_str = content.split("```json")[-1].split("```")[0].strip()
            elif "```" in content:
                # Find the largest JSON-looking block
                json_str = content.split("```")[-1].split("```")[0].strip()
            
            # Final sanity check for JSON start/end
            start_idx = json_str.find("{")
            end_idx = json_str.rfind("}")
            if start_idx != -1 and end_idx != -1:
                json_str = json_str[start_idx:end_idx + 1]
            
            roadmap_data = json.loads(json_str)
            
            return {
                "success": True,
                "roadmap_data": roadmap_data,
                "summary": roadmap_data.get("summary", {})
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to generate/parse roadmap: {str(e)}",
                "raw_response": content if 'content' in locals() else None
            }
