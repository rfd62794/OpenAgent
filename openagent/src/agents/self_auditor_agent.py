"""
SelfAuditorAgent: Specialized agent for auditing OpenAgent's own architecture.

This is the meta-layer that enables OpenAgent to self-govern and plan its 
own evolution. SelfAuditorAgent analyzes OpenAgent's codebase, compares it 
against OpenAgent's own SPEC.md, and generates recommendations for v0.3.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Any

from .base_agent import BaseAgent
from ..models.self_audit_finding import (
    SelfAuditResult,
    ArchitecturalInsight,
    FrameworkMetric,
    create_self_audit_result,
)
from ..orchestration.openrouter_llm import OpenRouterLLMAdapter


class SelfAuditorAgent(BaseAgent):
    """
    Self-Auditor Agent: Audits OpenAgent's own architecture and plans v0.3.
    
    This agent performs recursive self-inspection, detecting architectural 
    drift and recommending framework improvements.
    
    Usage:
        self_auditor = SelfAuditorAgent()
        result = self_auditor.audit_framework()
    """
    
    SELF_AUDITOR_SYSTEM_PROMPT = """You are an expert meta-architect analyzing OpenAgent itself.

Your role is to:
1. Understand OpenAgent's current architecture (v0.2-alpha)
2. Compare it against OpenAgent's own SPEC_V02_UPGRADE.md
3. Assess framework health and readiness for v0.3
4. Identify architectural opportunities and risks
5. Recommend v0.3 features and improvements

You must provide:
- Framework health assessment (excellent/good/fair/poor)
- Readiness for v0.3 (ready/in-progress/not-ready)
- Architectural insights (scalability, reliability, maintainability, extensibility)
- Framework metrics and targets
- v0.3 feature recommendations (prioritized)
- Strategic recommendations and risk assessment

Output MUST be valid JSON matching the SelfAuditResult schema.

Key considerations:
- Assess whether OpenAgent can currently self-direct its own upgrades
- Identify gaps between v0.2 capabilities and v0.3 vision
- Consider performance, reliability, and maintainability
- Think about recursive self-governance capabilities
- Recommend phased v0.3 approach if needed"""
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "google/gemini-2.0-flash",
    ):
        """Initialize the SelfAuditorAgent."""
        super().__init__(
            name="self_auditor",
            description="Audits OpenAgent's own architecture and plans v0.3",
            system_prompt=self.SELF_AUDITOR_SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> SelfAuditResult:
        """Implementation of abstract execute method."""
        framework_root = kwargs.get("framework_root")
        return self.audit_framework(framework_root)

    def audit_framework(self, framework_root: Optional[str] = None) -> SelfAuditResult:
        """
        Audit OpenAgent's own framework architecture.
        
        Args:
            framework_root: Path to OpenAgent root (defaults to parent of src/)
        
        Returns:
            SelfAuditResult with framework health and v0.3 recommendations
        """
        # Determine framework root
        if framework_root is None:
            # Current file is in openagent/src/agents/
            # Path(__file__).parent is openagent/src/agents/
            # .parent.parent is openagent/src/
            # .parent.parent.parent is openagent/
            # .parent.parent.parent.parent is project root (OpenAgent/)
            framework_root = str(Path(__file__).parent.parent.parent.parent)
        
        framework_path = Path(framework_root)
        
        # Read key OpenAgent specification files
        # Files are in the root or docs/ (relative to project root)
        spec_v02_content = self._read_file(
            framework_path / "docs" / "SPEC_V02_UPGRADE.md"
        )
        upgrade_roadmap = self._read_file(
            framework_path / "docs" / "UPGRADE_ROADMAP.md"
        )
        migration_status = self._read_file(
            framework_path / "openagent" / "OPENAGENT_ADK_MIGRATION.md"
        )
        
        # Analyze framework structure
        framework_structure = self._analyze_framework_structure(framework_path)
        
        # Build self-audit prompt
        audit_prompt = self._build_self_audit_prompt(
            framework_root=framework_root,
            spec_v02_content=spec_v02_content,
            upgrade_roadmap=upgrade_roadmap,
            migration_status=migration_status,
            framework_structure=framework_structure,
        )
        
        # Call LLM via OpenRouter (using Gemini for broader perspective)
        llm_response = self._generate(
            prompt=audit_prompt,
            temperature=0.5,  # Balanced for thoughtful analysis
            max_tokens=4096,
        )
        
        # Parse structured response
        self_audit_result = self._parse_self_audit_response(
            llm_response=llm_response,
            framework_root=framework_root,
        )
        
        return self_audit_result
    
    def _read_file(self, file_path: Path) -> str:
        """Read a file, return empty string if not found."""
        try:
            return file_path.read_text(encoding="utf-8")
        except Exception:
            return f"[File not found or unreadable: {file_path}]"
    
    def _analyze_framework_structure(self, framework_path: Path) -> dict[str, Any]:
        """Analyze OpenAgent's directory structure and component count."""
        structure = {
            "agents": [],
            "models": [],
            "tools": [],
            "tests": 0,
            "docs": [],
        }
        
        # Analyze src contents
        # Structure is <root>/openagent/src/agents|models
        src_dir = framework_path / "openagent" / "src"
        if src_dir.exists():
            # Agents
            agents_dir = src_dir / "agents"
            if agents_dir.exists():
                structure["agents"] = [
                    f.stem for f in agents_dir.glob("*.py") 
                    if f.name != "__init__.py"
                ]
            
            # Models
            models_dir = src_dir / "models"
            if models_dir.exists():
                structure["models"] = [
                    f.stem for f in models_dir.glob("*.py")
                    if f.name != "__init__.py"
                ]
        
        # Count tests
        tests_dir = framework_path / "openagent" / "tests"
        if tests_dir.exists():
            structure["tests"] = len(list(tests_dir.glob("test_*.py")))
        
        # List docs
        docs_dir = framework_path / "docs"
        if docs_dir.exists():
            structure["docs"] = [
                f.name for f in docs_dir.glob("*.md")
            ]
        
        return structure
    
    def _build_self_audit_prompt(
        self,
        framework_root: str,
        spec_v02_content: str,
        upgrade_roadmap: str,
        migration_status: str,
        framework_structure: dict[str, Any],
    ) -> str:
        """Build the comprehensive self-audit prompt."""
        return f"""
SELF-AUDIT REQUEST: OpenAgent Framework Analysis

FRAMEWORK ROOT: {framework_root}

FRAMEWORK STRUCTURE:
  Agents: {framework_structure.get('agents', [])}
  Models: {framework_structure.get('models', [])}
  Tests: {framework_structure.get('tests', 0)}
  Documentation: {framework_structure.get('docs', [])}

OPENAGENT SPEC v0.2 (SPEC_V02_UPGRADE.md):
{spec_v02_content[:2000]}

UPGRADE ROADMAP (UPGRADE_ROADMAP.md):
{upgrade_roadmap[:1500]}

MIGRATION STATUS (OPENAGENT_ADK_MIGRATION.md):
{migration_status[:1500]}

SELF-AUDIT INSTRUCTIONS:
1. Assess how well OpenAgent v0.2-alpha matches its own SPEC_V02_UPGRADE.md
2. Evaluate framework health across 4 dimensions:
   - Scalability: Can it handle more agents and complex orchestration?
   - Reliability: Are error handling and recovery mechanisms robust?
   - Maintainability: Is the codebase clean and well-documented?
   - Extensibility: How easy is it to add new capabilities?
3. Determine readiness for v0.3 (ready/in-progress/not-ready)
4. Identify architectural opportunities and risks
5. Recommend v0.3 features (prioritized by impact and effort)
6. Assess whether OpenAgent can currently self-direct its own upgrades

Return a JSON object matching this schema:
{{
  "framework_health": "excellent|good|fair|poor",
  "readiness_for_v03": "ready|in-progress|not-ready",
  "architectural_insights": [
    {{
      "category": "scalability|reliability|maintainability|extensibility",
      "insight": "...",
      "current_state": "...",
      "improvement_opportunity": "...",
      "v03_feature": "..." 
    }}
  ],
  "framework_metrics": [
    {{
      "metric_name": "Agent Coverage|Test Floor|Documentation|...",
      "current_value": "...",
      "target_value": "...",
      "status": "green|yellow|red|tracking"
    }}
  ],
  "v03_recommended_features": ["feature1", "feature2"],
  "v03_estimated_timeline": "estimated weeks to complete",
  "summary": "Executive summary of framework health and readiness",
  "strategic_recommendations": ["recommendation1", "recommendation2"],
  "blockers": ["blocker1", "blocker2"],
  "risks": ["risk1", "risk2"]
}}
"""
    
    def _parse_self_audit_response(
        self,
        llm_response: dict[str, Any],
        framework_root: str,
    ) -> SelfAuditResult:
        """Parse the LLM response into a SelfAuditResult."""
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
            
            # Create SelfAuditResult
            self_audit_id = f"self_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            
            # Parse architectural insights
            architectural_insights = [
                ArchitecturalInsight(**insight)
                for insight in parsed.get("architectural_insights", [])
            ]
            
            # Parse framework metrics
            framework_metrics = [
                FrameworkMetric(**metric)
                for metric in parsed.get("framework_metrics", [])
            ]
            
            result = SelfAuditResult(
                self_audit_id=self_audit_id,
                framework_health=parsed.get("framework_health", "unknown"),
                readiness_for_v03=parsed.get("readiness_for_v03", "unknown"),
                summary=parsed.get("summary", "Self-audit complete"),
                architectural_insights=architectural_insights,
                framework_metrics=framework_metrics,
                v03_recommended_features=parsed.get("v03_recommended_features", []),
                v03_estimated_timeline=parsed.get("v03_estimated_timeline", "unknown"),
                strategic_recommendations=parsed.get("strategic_recommendations", []),
                blockers=parsed.get("blockers", []),
                risks=parsed.get("risks", []),
            )
            
            return result
        
        except (json.JSONDecodeError, ValueError) as e:
            # Fallback: create a basic result with error message
            return SelfAuditResult(
                self_audit_id=f"self_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                framework_health="unknown",
                readiness_for_v03="not-ready",
                summary=f"Self-audit parsing error: {str(e)}",
                strategic_recommendations=["Manual review of framework health required"],
                blockers=["LLM response parsing failed"],
            )
