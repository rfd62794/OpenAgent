"""
VerificationAgent: Verifies execution results and detects regressions.

Re-audits after changes to confirm improvements and detect issues.
"""

from typing import Dict, Any, Optional

from openagent.src.agents.auditor_agent import AuditorAgent
from openagent.src.models.assessment_result import AssessmentResult
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter


class VerificationAgent(AuditorAgent):
    """
    Verification Agent: Confirms that changes improved the framework.
    
    Inherits from AuditorAgent but focuses on:
    1. Comparing before/after assessments
    2. Detecting regressions
    3. Confirming spec compliance improvements
    """
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "deepseek/deepseek-chat",
    ):
        """Initialize the VerificationAgent."""
        super().__init__(llm_adapter=llm_adapter, model=model)
        self.name = "verifier"
        self.description = "Verifies execution results and detects regressions"
    
    def execute(self, **kwargs) -> Any:
        """
        Execute the agent via the base class interface.
        
        Expected kwargs:
            repository_path: Repo path
            before_assessment: AssessmentResult
            after_assessment: AssessmentResult
        """
        repository_path = kwargs.get("repository_path", ".")
        before = kwargs.get("before_assessment")
        after = kwargs.get("after_assessment")
        
        if not before or not after:
            return {"success": False, "error": "Assessments missing for VerificationAgent"}
            
        return self.verify_execution(repository_path, before, after)
    
    def verify_execution(
        self,
        repository_path: str,
        before_assessment: AssessmentResult,
        after_assessment: AssessmentResult,
    ) -> Dict[str, Any]:
        """
        Verify that execution improved the framework.
        
        Args:
            repository_path: Path to the repository
            before_assessment: Assessment before changes
            after_assessment: Assessment after changes
        
        Returns:
            Verification result with improvements/regressions
        """
        print(f"\n🔍 Verifying execution results...")
        
        improvements = []
        regressions = []
        
        # Check overall health improvements
        # (Assuming health is mapped to a score internally or by the Auditor)
        
        # Check spec compliance
        if (not before_assessment.is_spec_compliant and 
            after_assessment.is_spec_compliant):
            improvements.append("✅ Now spec compliant")
        elif (before_assessment.is_spec_compliant and 
              not after_assessment.is_spec_compliant):
            regressions.append("⚠️  Spec compliance lost")
        
        # Check constitutional compliance
        if (not before_assessment.is_constitutional and 
            after_assessment.is_constitutional):
            improvements.append("✅ Now constitutional")
        elif (before_assessment.is_constitutional and 
              not after_assessment.is_constitutional):
            regressions.append("⚠️  Constitutional compliance lost")
        
        # Check test floor
        before_passed = before_assessment.test_floor_status.get("passed", 0)
        after_passed = after_assessment.test_floor_status.get("passed", 0)
        
        if after_passed > before_passed:
            improvements.append(f"✅ Tests improved: {before_passed} → {after_passed}")
        elif after_passed < before_passed:
            regressions.append(f"⚠️  Tests regressed: {before_passed} → {after_passed}")
        
        # Check drift
        before_drift = len(before_assessment.spec_drift_findings)
        after_drift = len(after_assessment.spec_drift_findings)
        
        if after_drift < before_drift:
            improvements.append(f"✅ Spec drift reduced: {before_drift} → {after_drift}")
        elif after_drift > before_drift:
            regressions.append(f"⚠️  Spec drift increased: {before_drift} → {after_drift}")
        
        return {
            "verified": len(regressions) == 0,
            "improvements": improvements,
            "regressions": regressions,
            "before": before_assessment.model_dump(),
            "after": after_assessment.model_dump(),
        }
