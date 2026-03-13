"""
AuditorAgent: Specialized agent for auditing repository compliance.

Refactored from v0.1 StateAssessor with ADK integration.
"""

import os
import json
from datetime import datetime
from typing import Optional, Any
from pathlib import Path

from openagent.src.agents.base_agent import BaseAgent
from openagent.src.models.assessment_result import (
    AssessmentResult,
    SpecDriftFinding,
    ConstitutionalViolation,
    create_assessment_result,
)
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter


class AuditorAgent(BaseAgent):
    """
    Auditor Agent: Examines repositories for spec drift and constitutional violations.
    
    Usage:
        auditor = AuditorAgent()
        result = auditor.audit(repository_path="/path/to/repo")
    """
    
    AUDITOR_SYSTEM_PROMPT = """You are an expert code auditor specialized in spec-driven development.

Your role is to:
1. Read the SPEC.md and understand the required functionality
2. Read the AGENT_CONTRACT.md to understand project constraints
3. Review the code and current.md to assess progress
4. Identify any deviations between SPEC.md and actual implementation
5. Check for violations of the CONSTITUTION.md principles (SOLID, KISS, Test Floor)

You must be thorough, fair, and precise. Provide a structured assessment with:
- Clear findings of spec drift
- Constitutional violations
- Test floor status (pass/skip/fail counts)
- Actionable recommendations

Output MUST be valid JSON matching the AssessmentResult schema."""
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "openai/gpt-4-turbo",
    ):
        """Initialize the AuditorAgent."""
        super().__init__(
            name="auditor",
            description="Audits repository compliance with SPEC.md and CONSTITUTION.md",
            system_prompt=self.AUDITOR_SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> AssessmentResult:
        """Implementation of abstract execute method."""
        repository_path = kwargs.get("repository_path")
        if not repository_path:
            raise ValueError("repository_path is required for AuditorAgent execution")
        return self.audit(repository_path)

    def audit(self, repository_path: str) -> AssessmentResult:
        """
        Audit a repository for spec drift and constitutional violations.
        
        Args:
            repository_path: Path to the repository to audit
        
        Returns:
            AssessmentResult with findings and recommendations
        """
        # Validate repository exists
        repo_path = Path(repository_path)
        if not repo_path.exists():
            raise ValueError(f"Repository not found: {repository_path}")
        
        # Read key files
        spec_content = self._read_file(repo_path / "SPEC.md")
        contract_content = self._read_file(repo_path / "AGENT_CONTRACT.md")
        constitution_content = self._read_file(repo_path / "CONSTITUTION.md")
        
        # current.md is in docs/state/
        current_path = repo_path / "docs" / "state" / "current.md"
        current_content = self._read_file(current_path)
        
        # Build audit prompt
        audit_prompt = self._build_audit_prompt(
            repository_path=repository_path,
            spec_content=spec_content,
            contract_content=contract_content,
            constitution_content=constitution_content,
            current_content=current_content,
        )
        
        # Call LLM via OpenRouter
        llm_response = self._generate(
            prompt=audit_prompt,
            temperature=0.3,  # Lower temperature for more deterministic output
            max_tokens=4096,
        )
        
        # Parse structured response
        assessment_result = self._parse_assessment_response(
            llm_response=llm_response,
            repository_path=repository_path,
        )
        
        return assessment_result
    
    def _build_audit_prompt(
        self,
        repository_path: str,
        spec_content: str,
        contract_content: str,
        constitution_content: str,
        current_content: str,
    ) -> str:
        """Build the comprehensive audit prompt."""
        return f"""
AUDIT REQUEST: Repository Compliance Assessment

REPOSITORY: {repository_path}

SPECIFICATION (SPEC.md):
{spec_content[:2000]}  # First 2000 chars

AGENT CONTRACT (AGENT_CONTRACT.md):
{contract_content[:1500]}  # First 1500 chars

CONSTITUTION (CONSTITUTION.md):
{constitution_content[:2000]}  # First 2000 chars

CURRENT STATE (docs/state/current.md):
{current_content[:1500]}  # First 1500 chars

AUDIT INSTRUCTIONS:
1. Compare actual implementation against SPEC.md requirements
2. Identify any deviations or incomplete features
3. Check for CONSTITUTION.md principle violations
4. Assess test coverage (required: 68 passed, 0 skipped, 0 failed)
5. Generate a detailed assessment with findings and recommendations

Return a JSON object matching this schema:
{{
  "is_spec_compliant": bool,
  "is_constitutional": bool,
  "spec_drift_findings": [
    {{"severity": "critical|warning|info", "finding": "...", "recommendation": "..."}}
  ],
  "constitutional_violations": [
    {{"principle": "SOLID|KISS|TestFloor", "violation": "...", "severity": "critical|warning"}}
  ],
  "test_floor_status": {{"passed": int, "skipped": int, "failed": int}},
  "summary": "Executive summary",
  "next_steps": ["action1", "action2"]
}}
"""
    
    def _read_file(self, file_path: Path) -> str:
        """Read a file, return empty string if not found."""
        try:
            return file_path.read_text()
        except Exception:
            return f"[File not found or unreadable: {file_path}]"
    
    def _parse_assessment_response(
        self,
        llm_response: dict[str, Any],
        repository_path: str,
    ) -> AssessmentResult:
        """Parse the LLM response into an AssessmentResult."""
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
            
            # Create AssessmentResult
            assessment_id = f"assess_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            
            from openagent.src.models.assessment_result import SpecDriftFinding
            
            result = AssessmentResult(
                assessment_id=assessment_id,
                repository_path=repository_path,
                is_spec_compliant=parsed.get("is_spec_compliant", False),
                is_constitutional=parsed.get("is_constitutional", False),
                overall_status="fail" if not parsed.get("is_spec_compliant") or not parsed.get("is_constitutional") else "pass",
                summary=parsed.get("summary", "Assessment complete"),
                spec_drift_findings=[
                    SpecDriftFinding(**f)
                    for f in parsed.get("spec_drift_findings", [])
                ],
                constitutional_violations=[
                    ConstitutionalViolation(**v)
                    for v in parsed.get("constitutional_violations", [])
                ],
                test_floor_status=parsed.get("test_floor_status", {}),
                next_steps=parsed.get("next_steps", []),
            )
            
            return result
        
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # Fallback: create a basic result with the LLM's raw response
            return create_assessment_result(
                assessment_id=f"assess_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                repository_path=repository_path,
                is_spec_compliant=False,
                is_constitutional=False,
                summary=f"Assessment parsing error: {str(e)}",
                next_steps=["Manual review required"],
            )
