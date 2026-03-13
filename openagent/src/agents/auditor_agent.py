import json
from typing import Dict, Any
from openagent.src.agents.base_agent import BaseAgent
from openagent.src.models.assessment_result import AssessmentResult
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter

AUDITOR_SYSTEM_PROMPT = """You are a senior software architect analyzing a repository.
Your goal is to detect spec drift and constitutional violations.
Extract the primary Goal and Why before listing files or modules.

CRITICAL OUTPUT RULES:
- Output ONLY valid JSON. No markdown. No explanation.
- Return exactly the schema defined in the AssessmentResult model.
- If you cannot produce valid JSON, output: {"error": "generation_failed"}
"""

class AuditorAgent(BaseAgent):
    """
    AuditorAgent: Responsible for repository compliance and spec drift detection.
    """
    
    def __init__(self, model: OpenRouterLLMAdapter):
        super().__init__(
            name="auditor",
            model=model,
            system_prompt=AUDITOR_SYSTEM_PROMPT,
            description="Audits repository compliance with SPEC.md"
        )

    def audit(self, scan_data: Dict[str, Any], doc_data: Dict[str, Any]) -> AssessmentResult:
        """
        Perform a repository audit based on scan and documentation data.
        """
        # Build the analysis prompt similar to legacy assessor.py
        prompt = self._build_audit_prompt(scan_data, doc_data)
        
        # Query model with temperature 0 for deterministic results
        response = self.query(prompt, temperature=0.0)
        
        # Parse and validate against the Pydantic model
        raw_text = response.get("text", "{}")
        try:
            # Handle potential markdown code blocks if necessary
            if "```" in raw_text:
                raw_text = raw_text.split("```")[1].replace("json", "").strip()
            
            data = json.loads(raw_text)
            
            # Additional validation logic (test_floor.ok)
            if "test_floor" in data:
                tf = data["test_floor"]
                tf["ok"] = tf.get("failing", 1) == 0 and tf.get("skipped", 1) == 0
                
            return AssessmentResult(**data)
        except Exception as e:
            raise ValueError(f"Failed to parse AssessmentResult from model response: {e}\nRaw response: {raw_text}")

    def _build_audit_prompt(self, scan_data: Dict[str, Any], doc_data: Dict[str, Any]) -> str:
        repo_name = scan_data.get("repo_name", "Unknown")
        file_tree = "\n".join(scan_data.get("file_tree", []))
        
        current_md = doc_data.get("current_md", {})
        
        return f"""
Repository: {repo_name}

FILE TREE:
{file_tree}

CURRENT STATE (from current.md):
Phase: {current_md.get('phase', 'unknown')}
What is built: {current_md.get('what_is_built', '')}
What is next: {current_md.get('what_is_next', '')}

Produce AssessmentResult JSON now.
"""
