"""
Test Coverage Agent: Assesses test infrastructure and coverage gaps.
Identifies what's at risk of breaking.
"""

from ..agents.base_agent import BaseAgent
from typing import Dict, Any, List
import json
from datetime import datetime


class TestCoverageAgent(BaseAgent):
    """
    Analyzes test infrastructure and identifies coverage gaps.
    """
    
    SYSTEM_PROMPT = """You are a QA engineer and test architect.

Assess test infrastructure across these dimensions:

1. **Test Structure**
   - Is there a tests/ directory?
   - What testing frameworks are used?
   - How are tests organized (unit/integration/e2e)?
   - Is there a test CI/CD pipeline?

2. **Coverage Assessment**
   - Estimate coverage percentage
   - Which modules have good coverage?
   - Which modules have poor/zero coverage?
   - Are critical paths tested?

3. **Critical Path Analysis**
   - What would break and be hard to find?
   - What core functionality is untested?
   - What dependencies are untested?
   - What error paths are untested?

4. **Test Quality**
   - Are tests comprehensive or superficial?
   - Are there flaky tests?
   - Are edge cases tested?
   - Are integration points tested?

5. **Coverage Gaps & Risks**
   - What's the highest-risk untested code?
   - What new features have no tests?
   - What would fail silently?
   - What's hardest to debug if broken?

6. **Test Maintenance**
   - Are tests easy to understand?
   - Are tests hard to maintain?
   - Are tests frequently breaking?
   - Do tests document expected behavior?

Provide specific examples and risk assessment.
Focus on: "What could go wrong that tests would catch?"
"""
    
    def __init__(self, llm_adapter=None, model="deepseek/deepseek-chat"):
        super().__init__(
            name="test_coverage_analyst",
            description="Analyzes test infrastructure and coverage gaps",
            system_prompt=self.SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def analyze_test_coverage(
        self,
        repo_structure: Dict[str, Any],
        code_files: List[str],
        test_files: List[str],
        code_state: Dict[str, Any],
        user_context: str = "",
    ) -> Dict[str, Any]:
        """
        Analyze test infrastructure and coverage.
        
        Returns:
        - Coverage estimate
        - Critical gaps
        - Risk assessment
        - Improvement recommendations
        """
        
        prompt = f"""
PROJECT CONTEXT:
{user_context or "General software project"}

CODE FILES ({len(code_files)} total):
{json.dumps(code_files[:20], indent=2, default=str)}
{f"... and {len(code_files) - 20} more" if len(code_files) > 20 else ""}

TEST FILES ({len(test_files)} total):
{json.dumps(test_files[:20], indent=2, default=str)}
{f"... and {len(test_files) - 20} more" if len(test_files) > 20 else ""}

CODE STATE:
{json.dumps(code_state, indent=2, default=str)}

ANALYSIS REQUIRED:

Provide a comprehensive test assessment:

1. **Test Infrastructure Status**
   - What test frameworks are being used?
   - Is there test infrastructure at all?
   - How are tests organized?
   - Is there CI/CD for tests?

2. **Coverage Estimate**
   - What % of code is tested? (Estimate)
   - Which modules are well-tested?
   - Which modules have no tests?
   - What's the ratio of test files to code files?

3. **Critical Path Testing**
   - What are the most critical code paths?
   - Are they tested?
   - What would break silently if they changed?
   - What error cases are untested?

4. **High-Risk Untested Areas**
   Rank by risk (highest first):
   - Module/function
   - Why it's critical
   - What could go wrong
   - Estimated effort to test

5. **Test Quality Assessment**
   - Are existing tests comprehensive?
   - Are there obvious gaps?
   - Are tests maintainable?
   - Are tests documenting expected behavior?

6. **Dependency Testing**
   - Are integrations with external systems tested?
   - Are error conditions tested?
   - Are timeouts/retries tested?
   - Are fallbacks tested?

7. **Quick Wins (Easy Tests to Add)**
   - What's easy to test but not tested?
   - What would give high coverage gain?
   - What would catch real bugs?

8. **Roadmap Recommendation**
   Phase 1 (Quick wins): Low effort, high value
   Phase 2 (Coverage): Medium effort, improves metrics
   Phase 3 (Quality): Higher effort, improves reliability

Provide specific file/function names.
Be honest about risk."""
        
        response = self._generate(
            prompt=prompt,
            temperature=0.3,
            max_tokens=4000,
        )
        
        return {
            "analysis": response.get("text", ""),
            "timestamp": datetime.utcnow().isoformat(),
        }

    def execute(self, **kwargs) -> Any:
        """
        Execute the agent's primary task: analyze test coverage.
        
        Expected kwargs:
            repo_structure: Dict[str, Any]
            code_files: List[str]
            test_files: List[str]
            code_state: Dict[str, Any]
            user_context: str (optional)
        """
        repo_structure = kwargs.get("repo_structure", {})
        code_files = kwargs.get("code_files", [])
        test_files = kwargs.get("test_files", [])
        code_state = kwargs.get("code_state", {})
        user_context = kwargs.get("user_context", "")
        
        return self.analyze_test_coverage(
            repo_structure=repo_structure,
            code_files=code_files,
            test_files=test_files,
            code_state=code_state,
            user_context=user_context,
        )
