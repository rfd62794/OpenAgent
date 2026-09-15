"""
Documentation Agent: Assesses documentation completeness and currency.
Helps track SDD (Spec-Driven Development) alignment.
"""

from ..agents.base_agent import BaseAgent
from typing import Dict, Any, List
import json
from datetime import datetime


class DocumentationAgent(BaseAgent):
    """
    Analyzes documentation health and spec alignment.
    """
    
    SYSTEM_PROMPT = """You are a technical documentation auditor.

Assess documentation across these dimensions:

1. **Specification Completeness**
   - Does SPEC.md exist and is current?
   - Are all major components documented?
   - Are design decisions recorded (ADRs)?
   - Are architecture diagrams clear?

2. **Specification-Code Alignment** (Critical for SDD)
   - Does code match documented design?
   - Are there undocumented features?
   - Are there documented features not implemented?
   - Are breaking changes documented?

3. **User-Facing Documentation**
   - Is there a README? Is it complete?
   - Are installation/setup instructions clear?
   - Are usage examples provided?
   - Is troubleshooting documented?

4. **Code-Level Documentation**
   - Module docstrings present?
   - Function documentation complete?
   - Complex logic explained?
   - Dependencies documented?

5. **Documentation Currency**
   - Last update date?
   - Any TODOs/FIXMEs in docs?
   - Version mismatches?
   - Outdated examples?

6. **Gaps & Risks**
   - What's documented but not implemented?
   - What's implemented but not documented?
   - What's confusing or ambiguous?
   - What would confuse a new contributor?

Provide specific examples and quotes from documentation.
Focus on: "Does the spec drive the code, or is the code driving the spec?"
"""
    
    def __init__(self, llm_adapter=None, model="deepseek/deepseek-chat"):
        super().__init__(
            name="documentation_analyst",
            description="Analyzes documentation completeness and SDD alignment",
            system_prompt=self.SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def analyze_documentation(
        self,
        repo_structure: Dict[str, Any],
        documentation_files: Dict[str, List[str]],
        code_state: Dict[str, Any],
        user_context: str = "",
    ) -> Dict[str, Any]:
        """
        Analyze documentation health and spec alignment.
        
        Returns:
        - Completeness score
        - Spec-code alignment assessment
        - Specific gaps and risks
        - Recommendations for improvement
        """
        
        prompt = f"""
PROJECT CONTEXT:
{user_context or "General software project"}

DOCUMENTATION FILES FOUND:
{json.dumps(documentation_files, indent=2, default=str)}

REPO STRUCTURE:
{json.dumps(repo_structure, indent=2, default=str)}

CODE STATE:
{json.dumps(code_state, indent=2, default=str)}

ANALYSIS REQUIRED:

Provide a comprehensive documentation health assessment:

1. **Specification Status**
   - Is there a SPEC.md or equivalent?
   - Is it up-to-date?
   - Does it define success criteria?
   - Are milestones/phases documented?

2. **Code-Spec Alignment** (Most Important for SDD)
   - What features are documented but NOT implemented?
   - What features are implemented but NOT documented?
   - How much drift is there between plan and reality?
   - Is the spec driving development or just describing it?

3. **Documentation Completeness**
   - Percentage estimate of what's documented
   - What's missing that should be there
   - What's unnecessary or redundant

4. **User Experience**
   - Can someone read the docs and understand the project?
   - Are setup instructions clear?
   - Are usage examples provided?

5. **Contributor Experience**
   - Can a new contributor understand the codebase?
   - Are design decisions explained?
   - Is the architecture documented?

6. **Risk Assessment**
   - What documentation drift creates risk?
   - What undocumented code is dangerous?
   - What would break if docs weren't updated?

7. **SDD Compliance** (Spec-Driven Development)
   - Is the specification the source of truth?
   - Is code change driving spec changes?
   - Are changes documented BEFORE implementation?
   - Are PRs validated against spec?

Provide specific examples, file names, and quotes.
Be brutally honest about gaps."""
        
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
        Execute the agent's primary task: analyze documentation.
        
        Expected kwargs:
            repo_structure: Dict[str, Any]
            documentation_files: Dict[str, List[str]]
            code_state: Dict[str, Any]
            user_context: str (optional)
        """
        repo_structure = kwargs.get("repo_structure", {})
        documentation_files = kwargs.get("documentation_files", {})
        code_state = kwargs.get("code_state", {})
        user_context = kwargs.get("user_context", "")
        
        return self.analyze_documentation(
            repo_structure=repo_structure,
            documentation_files=documentation_files,
            code_state=code_state,
            user_context=user_context,
        )
