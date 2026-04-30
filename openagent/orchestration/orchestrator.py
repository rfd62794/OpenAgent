"""
Main Orchestrator: Chains agents and tools into executable workflows.

This is the new control loop that replaces v0.1's cli.py run_flow().
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

from .agent_factory import get_agents
from ..models.assessment_result import AssessmentResult
from ..models.directive import Directive
from ..models.self_audit_finding import SelfAuditResult


class MainOrchestrator:
    """
    Main orchestrator for OpenAgent v0.2.
    
    Manages workflows:
    1. audit: Run AuditorAgent on a repository
    2. self-audit: Run SelfAuditorAgent on OpenAgent itself
    3. directive: Generate directive from assessment
    """
    
    def __init__(self, verbose: bool = True):
        """
        Initialize orchestrator.
        
        Args:
            verbose: Whether to print progress messages
        """
        self.verbose = verbose
        self.agents = get_agents()
        self.auditor = self.agents["auditor"]
        self.coder = self.agents["coder"]
        self.self_auditor = self.agents["self_auditor"]
    
    def _log(self, message: str):
        """Log a message if verbose mode is enabled."""
        if self.verbose:
            print(message)
    
    def audit_repository(self, repository_path: str) -> AssessmentResult:
        """
        Audit a repository using AuditorAgent.
        
        Args:
            repository_path: Path to repository to audit
        
        Returns:
            Assessment result
        """
        self._log(f"\n🔍 Starting audit of {repository_path}...")
        
        try:
            # Run auditor
            assessment = self.auditor.audit(repository_path)
            
            self._log(f"\n✅ Audit complete.")
            self._log(f"   Status: {assessment.overall_status}")
            self._log(f"   Spec Compliant: {assessment.is_spec_compliant}")
            self._log(f"   Constitutional: {assessment.is_constitutional}")
            self._log(f"   Assessment ID: {assessment.assessment_id}")
            
            return assessment
        
        except Exception as e:
            self._log(f"\n❌ Audit failed: {str(e)}")
            raise
    
    def audit_openagent_self(self) -> SelfAuditResult:
        """
        Audit OpenAgent's own architecture.
        
        This is the "self-aware" workflow that enables OpenAgent to
        analyze itself and plan v0.3.
        
        Returns:
            Self-audit result
        """
        self._log("\n🔄 Starting self-audit of OpenAgent...")
        
        try:
            # Determine OpenAgent's root directory
            # Assuming this file is at openagent/src/orchestration/orchestrator.py
            openagent_root = str(Path(__file__).parent.parent.parent.parent)
            
            self._log(f"   Framework root: {openagent_root}")
            
            # Run self-auditor
            result = self.self_auditor.audit_framework(openagent_root)
            
            self._log(f"\n✅ Self-audit complete.")
            self._log(f"   Framework Health: {result.framework_health}")
            self._log(f"   Readiness for v0.3: {result.readiness_for_v03}")
            self._log(f"   v0.3 Features Recommended: {len(result.v03_recommended_features)}")
            self._log(f"   Self-Audit ID: {result.self_audit_id}")
            
            return result
        
        except Exception as e:
            self._log(f"\n❌ Self-audit failed: {str(e)}")
            raise
    
    def generate_directive(self, assessment: AssessmentResult) -> Directive:
        """
        Generate an implementation directive from an assessment.
        
        Args:
            assessment: Assessment result from AuditorAgent
        
        Returns:
            Directive with implementation plan
        """
        self._log(f"\n📋 Generating directive from assessment {assessment.assessment_id}...")
        
        try:
            # Run coder
            directive = self.coder.generate_directive(assessment)
            
            self._log(f"\n✅ Directive generated.")
            self._log(f"   Title: {directive.title}")
            self._log(f"   Effort: {directive.estimated_effort}")
            self._log(f"   Code Changes: {len(directive.code_changes)}")
            self._log(f"   Test Requirements: {len(directive.test_requirements)}")
            self._log(f"   Directive ID: {directive.directive_id}")
            
            return directive
        
        except Exception as e:
            self._log(f"\n❌ Directive generation failed: {str(e)}")
            raise
    
    def full_workflow(self, repository_path: str) -> Dict[str, Any]:
        """
        Execute the full workflow: Audit → Analyze → Directive.
        
        Args:
            repository_path: Path to repository to process
        
        Returns:
            Dictionary with all results
        """
        self._log("\n" + "=" * 60)
        self._log("OPENAGENT FULL WORKFLOW")
        self._log("=" * 60)
        
        try:
            # Step 1: Audit
            assessment = self.audit_repository(repository_path)
            
            # Step 2: Generate Directive
            directive = self.generate_directive(assessment)
            
            self._log("\n" + "=" * 60)
            self._log("WORKFLOW COMPLETE ✅")
            self._log("=" * 60)
            
            return {
                "success": True,
                "assessment": assessment,
                "directive": directive,
                "timestamp": datetime.utcnow().isoformat(),
            }
        
        except Exception as e:
            self._log("\n" + "=" * 60)
            self._log("WORKFLOW FAILED ❌")
            self._log("=" * 60)
            
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }
    
    def self_governance_workflow(self) -> Dict[str, Any]:
        """
        Execute the self-governance workflow: SelfAudit → Plan v0.3.
        
        This is the inflection point where OpenAgent becomes self-aware
        and can autonomously plan its own evolution.
        
        Returns:
            Dictionary with self-audit results
        """
        self._log("\n" + "=" * 60)
        self._log("OPENAGENT SELF-GOVERNANCE WORKFLOW")
        self._log("=" * 60)
        
        try:
            # Run self-audit
            self_audit_result = self.audit_openagent_self()
            
            self._log("\n" + "=" * 60)
            self._log("SELF-GOVERNANCE WORKFLOW COMPLETE ✅")
            self._log("=" * 60)
            
            return {
                "success": True,
                "self_audit_result": self_audit_result,
                "timestamp": datetime.utcnow().isoformat(),
            }
        
        except Exception as e:
            self._log("\n" + "=" * 60)
            self._log("SELF-GOVERNANCE WORKFLOW FAILED ❌")
            self._log("=" * 60)
            
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }


# Global orchestrator instance
_orchestrator = None


def get_orchestrator(verbose: bool = True) -> MainOrchestrator:
    """Get or create the global orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = MainOrchestrator(verbose=verbose)
    return _orchestrator
