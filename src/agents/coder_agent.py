"""
CoderAgent: Specialized agent for generating implementation directives.

Refactored from v0.1 DirectiveWriter with ADK integration.
"""

import json
from datetime import datetime
from typing import Optional, Any

from .base_agent import BaseAgent
from ..models.assessment_result import AssessmentResult
from ..models.directive import (
    Directive,
    CodeChange,
    TestRequirement,
    create_directive,
)
from ..orchestration.openrouter_llm import OpenRouterLLMAdapter


class CoderAgent(BaseAgent):
    """
    Coder Agent: Generates implementation directives based on audit findings.
    
    Takes an AuditorAgent assessment and produces atomic, executable directives
    that address spec drift, constitutional violations, and feature implementation.
    
    Usage:
        coder = CoderAgent()
        directive = coder.generate_directive(assessment_result)
    """
    
    CODER_SYSTEM_PROMPT = """You are an expert implementation architect specialized in spec-driven development.

Your role is to:
1. Analyze an AuditorAgent assessment of a repository
2. Identify the highest-priority issue to address
3. Generate a detailed, atomic implementation directive
4. Ensure the directive is testable and follows SOLID principles

You must produce a structured directive with:
- Clear title and description
- Specific code changes (with file paths and snippets)
- Test requirements and success criteria
- Execution order and dependencies
- Effort estimation and atomicity level

Output MUST be valid JSON matching the Directive schema.

Key principles:
- Each directive should be completable in 1-2 hours
- Code must follow the project's CONSTITUTION.md
- All changes must include corresponding tests
- Dependencies must be explicit
- No "vibe-coding" - every change must address the SPEC.md"""
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "deepseek/deepseek-chat",
    ):
        """Initialize the CoderAgent."""
        super().__init__(
            name="coder",
            description="Generates implementation directives from audit findings",
            system_prompt=self.CODER_SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> Directive:
        """Implementation of abstract execute method."""
        assessment = kwargs.get("assessment")
        if not assessment:
            raise ValueError("assessment is required for CoderAgent execution")
        # Handle dict or AssessmentResult object
        if isinstance(assessment, dict):
             from ..models.assessment_result import AssessmentResult
             assessment = AssessmentResult(**assessment)
        return self.generate_directive(assessment)

    def generate_directive(self, assessment: AssessmentResult) -> Directive:
        """
        Generate an implementation directive based on an AuditorAgent assessment.
        
        Args:
            assessment: AssessmentResult from AuditorAgent
        
        Returns:
            Directive with implementation plan
        """
        # Build generation prompt
        generation_prompt = self._build_generation_prompt(assessment)
        
        # Call LLM via OpenRouter
        llm_response = self._generate(
            prompt=generation_prompt,
            temperature=0.7,  # Higher for creative implementation
            max_tokens=4096,
        )
        
        # Parse structured response
        directive = self._parse_directive_response(
            llm_response=llm_response,
            assessment=assessment,
        )
        
        return directive
    
    def _build_generation_prompt(self, assessment: AssessmentResult) -> str:
        """Build the directive generation prompt from assessment."""
        
        # Format findings for the prompt
        spec_drift_summary = "\n".join([
            f"  - [{finding.severity}] {finding.finding} → {finding.recommendation}"
            for finding in assessment.spec_drift_findings[:5]  # Top 5
        ])
        
        constitutional_summary = "\n".join([
            f"  - [{violation.severity}] {violation.principle}: {violation.violation}"
            for violation in assessment.constitutional_violations[:3]  # Top 3
        ])
        
        return f"""
DIRECTIVE GENERATION REQUEST

Assessment ID: {assessment.assessment_id}
Repository: {assessment.repository_path}
Overall Status: {assessment.overall_status}

ASSESSMENT SUMMARY:
{assessment.summary}

SPEC DRIFT FINDINGS (Top Priority):
{spec_drift_summary if spec_drift_summary else "  - No spec drift findings"}

CONSTITUTIONAL VIOLATIONS:
{constitutional_summary if constitutional_summary else "  - No constitutional violations"}

TEST FLOOR STATUS:
  Passed: {assessment.test_floor_status.get('passed', '?')}
  Skipped: {assessment.test_floor_status.get('skipped', '?')}
  Failed: {assessment.test_floor_status.get('failed', '?')}

INSTRUCTIONS:
1. Identify the HIGHEST PRIORITY issue to address (prefer spec drift > violations > features)
2. Generate ONE atomic directive that addresses this issue
3. Include specific code changes with file paths
4. Specify test requirements
5. Estimate effort as 'quick', 'medium', or 'large'

Return a JSON object matching this schema:
{{
  "title": "Short title of the directive",
  "description": "Detailed explanation of what this accomplishes",
  "spec_requirement": "Which SPEC.md requirement this addresses",
  "code_changes": [
    {{
      "file_path": "src/path/to/file.py",
      "operation": "create|modify|delete|refactor",
      "description": "What change to make and why",
      "code_snippet": "# code to add/modify (optional)",
      "dependencies": ["other/file.py"]
    }}
  ],
  "execution_order": ["src/path/to/file1.py", "src/path/to/file2.py"],
  "test_requirements": [
    {{
      "test_type": "unit|integration|e2e",
      "test_description": "What the test verifies",
      "success_criteria": "How to know it passes"
    }}
  ],
  "test_floor_requirement": {{"passed": 68, "skipped": 0, "failed": 0}},
  "atomicity": "atomic|phased",
  "estimated_effort": "quick|medium|large",
  "blocking_on": []
}}
"""
    
    def _parse_directive_response(
        self,
        llm_response: dict[str, Any],
        assessment: AssessmentResult,
    ) -> Directive:
        """Parse the LLM response into a Directive."""
        try:
            # Extract JSON from response
            response_text = llm_response["text"]
            
            # Try to extract JSON from markdown code blocks
            if "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                json_str = response_text[json_start:json_end].strip()
            elif "```" in response_text:
                json_start = response_text.find("```") + 3
                json_end = response_text.find("```", json_start)
                json_str = response_text[json_start:json_end].strip()
            else:
                json_str = response_text
            
            # Parse JSON
            parsed = json.loads(json_str)
            
            # Create Directive
            directive_id = f"dir_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            
            # Parse code changes
            code_changes = [
                CodeChange(**change)
                for change in parsed.get("code_changes", [])
            ]
            
            # Parse test requirements
            test_requirements = [
                TestRequirement(**test)
                for test in parsed.get("test_requirements", [])
            ]
            
            directive = Directive(
                directive_id=directive_id,
                parent_assessment_id=assessment.assessment_id,
                title=parsed.get("title", "Untitled Directive"),
                description=parsed.get("description", ""),
                spec_requirement=parsed.get("spec_requirement", "Unknown"),
                code_changes=code_changes,
                test_requirements=test_requirements,
                execution_order=parsed.get("execution_order", []),
                test_floor_requirement=parsed.get("test_floor_requirement", {}),
                atomicity=parsed.get("atomicity", "atomic"),
                estimated_effort=parsed.get("estimated_effort", "medium"),
                blocking_on=parsed.get("blocking_on", []),
            )
            
            return directive
        
        except (json.JSONDecodeError, ValueError) as e:
            # Fallback: create a basic directive with error message
            return Directive(
                directive_id=f"dir_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                parent_assessment_id=assessment.assessment_id,
                title="Directive Generation Error",
                description=f"Failed to parse LLM response: {str(e)}",
                spec_requirement="N/A",
                is_executable=False,
                requires_human_review=True,
            )
