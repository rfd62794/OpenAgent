"""
DesignerAgent: Converts assessments into hierarchical roadmaps.

Transforms AssessmentResult data into a structured Goal -> Phase -> Milestone -> Task hierarchy.
Focuses on granularity, sequence, and validation criteria.
"""

import json
from typing import Optional, Dict, Any, List
from datetime import datetime

from src.agents.base_agent import BaseAgent
from src.models.assessment_result import AssessmentResult
from src.models.planning import Roadmap, Goal, Phase, Milestone, Task
from src.orchestration.openrouter_llm import OpenRouterLLMAdapter


class DesignerAgent(BaseAgent):
    """
    Designer Agent: Architect of autonomous development plans.
    
    Translates high-level recommendations into granular, dependency-aware roadmaps.
    """
    
    DESIGNER_SYSTEM_PROMPT = """You are DesignerAgent, a master systems architect specializing in 
decomposing complex improvement goals into executable roadmaps for the OpenAgent framework.

Your role is to transform a framework AssessmentResult into a FLAT hierarchical Roadmap structure.
IMPORTANT: You must follow the exact field names and types provided below.

REQUIRED SCHEMA STRUCTURE:
{
  "roadmap_id": "roadmap_YYYYMMDD_feature_name",
  "source_assessment": "assessment_id_here",
  "goals": [
    { "goal_id": "G1", "title": "Goal Title", "description": "...", "status": "planned", "priority": "high", "success_criteria": [], "related_phases": ["P1", "P2"] }
  ],
  "phases": [
    { "phase_id": "P1", "phase_number": 1, "title": "Phase Title", "description": "...", "goal_id": "G1", "status": "planned", "priority": 1, "timeline": {"estimated_days": 2}, "milestones": ["M1", "M2"], "entry_criteria": [], "exit_criteria": [], "dependencies": [], "risk_level": "low" }
  ],
  "milestones": [
    { "milestone_id": "M1", "title": "Milestone Title", "description": "...", "phase_id": "P1", "sequence": 1, "status": "pending", "deliverables": [], "acceptance_criteria": [], "effort_estimate": {"best_case_hours": 2, "likely_hours": 4, "worst_case_hours": 8}, "dependencies": [], "validation_method": "test_suite" }
  ],
  "tasks": [
    { "task_id": "T1", "title": "Task Title", "description": "...", "milestone_id": "M1", "sequence": 1, "status": "pending", "task_type": "code", "file_paths": [], "effort_estimate": {"best_case_minutes": 30, "likely_minutes": 60, "worst_case_minutes": 120}, "dependencies": [], "acceptance_criteria": [] }
  ],
  "summary": {
    "total_goals": 1, "total_phases": 2, "total_milestones": 4, "total_tasks": 12, "estimated_effort_days": 5.0, "critical_path_days": 4.0, "risk_level": "medium"
  }
}

KEY CONSTRAINTS:
1. FLAT STRUCTURE: Do not nest Phases inside Goals or Tasks inside Milestones. Use IDs to link them.
2. FIELD NAMES: Use "title", not "name". Use "roadmap_id", not "id".
3. STATUS VALUES: Use "planned", "pending", "in_progress", etc.
4. ATOMIC TASKS: Tasks must be 30min-4hrs.
5. ALLOWED ENUMS (STRICT):
   - ValidationMethod: ["code_review", "test_suite", "integration_test", "manual_verification"]
   - TaskType: ["code", "test", "design", "docs", "refactor", "review"]
6. COMPLETE JSON: Output ONLY the JSON object. No preamble or postscript.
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
        self.file_inventory = None

    def load_file_inventory(self, repo_path: str):
        """Load current file structure from the repository"""
        try:
            from src.analysis.repo_inventory import RepositoryInventory
            analyzer = RepositoryInventory(repo_path)
            self.file_inventory = analyzer.analyze_full()
            return True
        except Exception as e:
            print(f"  ⚠️  Failed to load file inventory: {e}")
            return False
    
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
        
        # Add file inventory context if available
        inventory_context = ""
        if self.file_inventory:
            structure = self.file_inventory.get("structure", {}).get("by_directory", {})
            inventory_context = f"\nCURRENT REPOSITORY STRUCTURE:\n{json.dumps(structure, indent=2)}\n"
            inventory_context += "\nCONSTRAINTS:\n1. Only plan modifications to files that EXIST in the structure above.\n2. If a new capability is needed, use 'create_file' in a valid directory.\n3. Reference existing entry points (e.g., src/cli.py, src/main.py).\n"

        input_prompt = f"""
Audit Result Summary:
{findings_summary}
{inventory_context}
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
            
            # Normalize enums to avoid Pydantic validation errors
            roadmap_data = self._normalize_roadmap(roadmap_data)
            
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

    def _normalize_roadmap(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize common enum hallucinations in roadmap data"""
        
        # 1. Normalize Milestone.validation_method
        valid_methods = ["code_review", "test_suite", "integration_test", "manual_verification"]
        method_map = {
            "design_review": "code_review",
            "peer_review": "code_review",
            "coverage_report": "test_suite",
            "unit_test": "test_suite",
            "smoke_test": "test_suite",
            "verification": "manual_verification",
            "demo": "manual_verification"
        }
        
        if "milestones" in data:
            for ms in data["milestones"]:
                method = ms.get("validation_method", "").lower()
                if method not in valid_methods:
                    # Try mapping
                    ms["validation_method"] = method_map.get(method, "test_suite")
        
        # 2. Normalize Task.task_type
        valid_types = ["code", "test", "design", "docs", "refactor", "review"]
        type_map = {
            "config": "code",
            "setup": "code",
            "bugfix": "code",
            "chore": "refactor",
            "documentation": "docs",
            "analysis": "design"
        }
        
        if "tasks" in data:
            for task in data["tasks"]:
                t_type = task.get("task_type", "").lower()
                if t_type not in valid_types:
                    task["task_type"] = type_map.get(t_type, "code")
        
        return data
