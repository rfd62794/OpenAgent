"""
FullLoopOrchestrator: Complete autonomous evolution loop with safety guardrails.
"""

import time
import json
import logging
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any

from src.orchestration.openrouter_llm import _cost_tracker
from src.orchestration.agent_factory import get_agents
from src.orchestration.granular_orchestrator import GranularPlanningOrchestrator
from src.analysis.project_analyzer import PythonProjectAnalyzer
from src.agents.executor_agent import ExecutorAgent
from src.agents.verification_agent import VerificationAgent
from src.models.evolution_cycle import CycleResult, EvolutionSummary
from src.models.planning.roadmap import Roadmap
from src.models.code_analysis import Step, ElaboratedTask
from src.utils.logger import get_logger

logger = logging.getLogger(__name__)

class CostSafetyChecker:
    """Pre-flight cost checks to enforce budget safety."""
    
    def __init__(self, budget_file: str = "logs/budget.json"):
        self.budget_file = Path(budget_file)
        self.logger = logger
    
    def _load_budget(self) -> Dict[str, float]:
        """Load budget configuration."""
        if self.budget_file.exists():
            try:
                return json.loads(self.budget_file.read_text())
            except Exception as e:
                self.logger.error(f"Failed to load budget file: {e}")
                return {}
        return {}
    
    def check_before_operation(
        self,
        operation: str,
        estimated_cost: float = 0.05,  # Default safety buffer
    ) -> bool:
        """Check if operation is safe to proceed within budget."""
        budget = self._load_budget()
        limit = budget.get("limit")
        
        if limit is None:
            return True  # No budget limit set
        
        current_spend = _cost_tracker.total_cost
        projected = current_spend + estimated_cost
        
        if projected > limit:
            self.logger.error(
                f"Operation '{operation}' would exceed budget: "
                f"${current_spend:.4f} + estimated ${estimated_cost:.4f} > limit ${limit:.4f}"
            )
            return False
            
        alert_at = budget.get("alert_threshold", limit * 0.8)
        if projected > alert_at:
            self.logger.warning(
                f"Operation '{operation}' approaching budget limit: "
                f"Projected ${projected:.4f} of ${limit:.4f}"
            )
            
        return True

class FullLoopOrchestrator:
    """
    Complete autonomous evolution loop with production-grade safety.
    """
    
    def __init__(self, verbose: bool = True, logs_dir: str = "logs"):
        self.verbose = verbose
        self.logger = get_logger(logs_dir)
        self.agents = get_agents()
        self.self_auditor = self.agents["self_auditor"]
        self.elaborator = self.agents["elaborator"]
        self.executor = ExecutorAgent()
        self.verifier = VerificationAgent()
        self.granular_orchestrator = GranularPlanningOrchestrator()
        self.analyzer = PythonProjectAnalyzer
        self.designer = self.agents.get("designer")
        self.directive_generator = self.agents.get("directive_generator")
        self.cost_safety = CostSafetyChecker(f"{logs_dir}/budget.json")
    
    def _log(self, message: str, level: str = "info"):
        if self.verbose:
            prefix = "   " if level == "detail" else ""
            symbol = "   " if level == "detail" else "•"
            print(f"{prefix}{symbol} {message}")
    
    def evolve_one_cycle(
        self,
        repository_path: str,
        cycle_number: int,
    ) -> CycleResult:
        """Execute one complete evolution cycle with budget safety."""
        
        # PRE-FLIGHT BUDGET CHECK
        if not self.cost_safety.check_before_operation(f"Cycle {cycle_number}"):
            raise Exception(f"Budget exceeded before starting Cycle {cycle_number}")

        cycle_start = time.time()
        cycle_start_cost = _cost_tracker.total_cost
        
        self._log(f"\n{'='*60}")
        self._log(f"EVOLUTION CYCLE {cycle_number}")
        self._log(f"{'='*60}", level="detail")
        
        cycle_result = CycleResult(cycle_number=cycle_number)
        
        try:
            # PHASE 1: AUDIT
            self._log(f"\n[Phase 1/5] Self-Audit")
            self.logger.phase_start("Self-Audit", cycle_number)
            
            assessment = self.self_auditor.audit_framework(repository_path)
            cycle_result.audit_result = assessment.dict()
            cycle_result.framework_health_before = assessment.framework_health
            
            self.logger.save_artifact(f"assessment_{cycle_number}", assessment.dict(), cycle_number)
            
            if not assessment.v03_recommended_features:
                self._log("✓ Framework at optimal state. No more improvements recommended.")
                self.logger.phase_end("Self-Audit", cycle_number, "optimal")
                cycle_result.overall_status = "success"
                return cycle_result
            
            # PHASE 2: DESIGN
            self._log(f"\n[Phase 2/5] Strategic Planning")
            self.logger.phase_start("Planning", cycle_number)
            
            feedback = self.read_directive_feedback()
            roadmap = self._design_from_audit(assessment, repository_path, feedback=feedback)
            cycle_result.plan_result = roadmap.dict()
            
            self.logger.save_artifact(f"roadmap_{cycle_number}", roadmap.dict(), cycle_number)
            self.logger.phase_end("Planning", cycle_number, "success")
            
            # PHASE 3: ELABORATE
            self._log(f"\n[Phase 3/5] Task Elaboration")
            analyzer = self.analyzer(repository_path)
            codebase_map = analyzer.analyze(verbose=False)
            
            elaborated_tasks = []
            for task in roadmap.tasks:
                skeletons = self.elaborator.blueprint_task(task, verbose=self.verbose)
                if not skeletons:
                    raise Exception(f"Failed to blueprint task: {task.title}")
                
                steps = []
                total_minutes = 0
                for skeleton in skeletons:
                    detail = self.elaborator.flesh_out_step(
                        skeleton=skeleton,
                        codebase_map=codebase_map,
                        task_context={"title": task.title, "description": task.description},
                        verbose=self.verbose
                    )
                    
                    step = Step(
                        step_id=skeleton.step_id,
                        sequence=skeleton.sequence,
                        title=skeleton.title,
                        description=skeleton.description,
                        action_type=skeleton.action_type,
                        file_path=skeleton.file_path,
                        line_number=skeleton.line_number,
                        code_to_insert=detail.code_to_insert,
                        before_code=detail.before_code,
                        after_code=detail.after_code,
                        pattern_source=detail.pattern_source,
                        estimated_minutes=detail.estimated_minutes,
                        success_criteria=detail.success_criteria,
                        validation_method=detail.validation_method,
                        rollback_action=detail.rollback_action
                    )
                    steps.append(step)
                    total_minutes += detail.estimated_minutes
                
                elaborated = ElaboratedTask(
                    task_id=task.task_id,
                    title=task.title,
                    original_task=task.dict(),
                    steps=steps,
                    refined_effort_minutes=total_minutes,
                    refined_risk_level="low" if total_minutes < 120 else "medium",
                    blockers=[],
                    dependencies=task.dependencies,
                    execution_order=[s.sequence for s in steps]
                )
                elaborated_tasks.append(elaborated)
                cycle_result.elaboration_results.append(elaborated.dict())
            
            self.logger.save_artifact(f"elaboration_{cycle_number}", [t.dict() for t in elaborated_tasks], cycle_number)
            self.logger.phase_end("Elaboration", cycle_number, "success")
            
            # PHASE 4: EXECUTE
            if not elaborated_tasks:
                raise Exception("No tasks to execute")
            
            task_to_execute = elaborated_tasks[0]
            cycle_result.task_executed = task_to_execute.title
            
            self._log(f"\n[Phase 4/5] Execution: {task_to_execute.title}")
            self.logger.phase_start("Execution", cycle_number)
            
            execution_report = self.executor.execute_elaborated_task(
                elaborated_task=task_to_execute,
                repository_path=repository_path,
                dry_run=False,
                allow_rollback=True,
            )
            cycle_result.execution_result = execution_report.dict()
            
            if execution_report.overall_status != "success":
                self.logger.phase_end("Execution", cycle_number, f"failed: {execution_report.overall_status}")
                cycle_result.overall_status = "failed"
                return cycle_result
            
            self.logger.phase_end("Execution", cycle_number, "success")
            
            # PHASE 5: VERIFY
            self._log(f"\n[Phase 5/5] Verification")
            self.logger.phase_start("Verification", cycle_number)
            
            assessment_after = self.self_auditor.audit_framework(repository_path)
            cycle_result.framework_health_after = assessment_after.framework_health
            
            verification = self.verifier.verify_execution(
                repository_path=repository_path,
                before_assessment=assessment,
                after_assessment=assessment_after,
            )
            cycle_result.verification_result = verification
            
            if hasattr(verification, 'get'):
                cycle_result.improvements_detected = verification.get("improvements", [])
                cycle_result.regressions_detected = verification.get("regressions", [])
            
            if assessment_after.v03_recommended_features:
                cycle_result.next_priority = assessment_after.v03_recommended_features[0]
            
            cycle_result.overall_status = "success"
            self.logger.phase_end("Verification", cycle_number, "success")
            
        except Exception as e:
            self._log(f"✗ Cycle failed with error: {str(e)}")
            self.logger.step(f"cycle_{cycle_number}", f"Error: {str(e)}", level="error")
            cycle_result.overall_status = "failed"
            cycle_result.blockers.append(str(e))
        
        finally:
            cycle_result.duration_seconds = time.time() - cycle_start
            cycle_end_cost = _cost_tracker.total_cost
            cycle_cost = cycle_end_cost - cycle_start_cost
            
            self.logger.log_with_cost(
                "INFO",
                f"Cycle {cycle_number} completed. Duration: {cycle_result.duration_seconds:.1f}s",
                {"cycle_cost_usd": round(cycle_cost, 6), "total_cost_usd": round(cycle_end_cost, 6)}
            )
            self._log(f"\nCycle duration: {cycle_result.duration_seconds:.1f}s | Cost: ${cycle_cost:.6f}", level="detail")
        
        return cycle_result

    def read_directive_feedback(self) -> str:
        try:
            from src.analysis.directive_tracker import DirectiveTracker
            tracker = DirectiveTracker()
            return tracker.generate_feedback_report()
        except ImportError:
            return ""
    
    def _design_from_audit(self, assessment, repository_path: str, feedback: Optional[str] = None) -> Roadmap:
        if self.designer:
            self.designer.load_file_inventory(repository_path)
            constraints = {"previous_cycle_feedback": feedback} if feedback else {}
            res = self.designer.generate_roadmap(assessment, constraints=constraints)
            if res.get("success"):
                return Roadmap(**res["roadmap_data"])
        
        # Static Fallback
        top_feature = assessment.v03_recommended_features[0] if assessment.v03_recommended_features else "Generic Improvement"
        roadmap_data = {
            "roadmap_id": f"roadmap_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}",
            "source_assessment": "manual_audit",
            "goals": [{"goal_id": "goal_01", "title": f"Implement {top_feature}", "description": "", "status": "planned", "priority": "high", "success_criteria": [], "related_phases": []}],
            "phases": [{"phase_id": "phase_01", "phase_number": 1, "title": "Implementation", "description": "", "goal_id": "goal_01", "status": "planned", "priority": 1, "timeline": {}, "milestones": [], "entry_criteria": [], "exit_criteria": [], "dependencies": [], "risk_level": "medium"}],
            "milestones": [],
            "tasks": [{"task_id": "task_01", "title": f"Create {top_feature}", "description": "", "milestone_id": "m1", "sequence": 1, "status": "pending", "task_type": "code", "file_paths": ["."], "effort_estimate": {"best_case_minutes": 60, "likely_minutes": 120, "worst_case_minutes": 240}, "dependencies": [], "acceptance_criteria": []}],
            "summary": {"total_goals": 1, "total_phases": 1, "total_milestones": 0, "total_tasks": 1, "estimated_effort_days": 1, "critical_path_days": 1, "risk_level": "medium", "total_effort_minutes": 120}
        }
        return Roadmap(**roadmap_data)
    
    def evolve_autonomous(
        self,
        repository_path: str,
        max_cycles: int = 5,
    ) -> EvolutionSummary:
        """Run autonomous evolution for multiple cycles with global plan safety."""
        self._log(f"\n{'='*60}")
        self._log(f"AUTONOMOUS EVOLUTION")
        self._log(f"Max cycles: {max_cycles}")
        self._log(f"{'='*60}")
        
        # PRE-FLIGHT GLOBAL CHECK
        if not self.cost_safety.check_before_operation("Autonomous Evolution", estimated_cost=0.10):
            self._log("❌ STOPPED: Global budget safety check failed.")
            return EvolutionSummary(total_cycles=max_cycles, cycles_completed=0, cycles_successful=0, cycles_failed=0, total_files_created=0, total_files_modified=0, total_lines_added=0, health_start=0, health_end=0, health_improved=False, all_improvements=[], all_blockers=["Budget exceeded"], cycle_results=[], end_time=datetime.now(timezone.utc), total_duration_seconds=0, final_framework_state={})

        self.logger.phase_start("Evolution", 0)
        start_time = datetime.now(timezone.utc)
        cycle_results = []
        
        initial_assessment = self.self_auditor.audit_framework(repository_path)
        initial_health = initial_assessment.framework_health
        
        for cycle_num in range(1, max_cycles + 1):
            try:
                cycle_result = self.evolve_one_cycle(repository_path, cycle_num)
                cycle_results.append(cycle_result)
                
                if cycle_result.overall_status != "success":
                    self._log(f"\n⚠️  Cycle {cycle_num} failed. Stopping evolution.")
                    break
                
                if not cycle_result.next_priority:
                    self._log(f"\n✓ Framework at optimal state. Stopping evolution.")
                    break
            except Exception as e:
                self._log(f"❌ Stopped: {e}")
                break
        
        final_assessment = self.self_auditor.audit_framework(repository_path)
        end_time = datetime.now(timezone.utc)
        
        summary = EvolutionSummary(
            total_cycles=max_cycles,
            cycles_completed=len(cycle_results),
            cycles_successful=sum(1 for cr in cycle_results if cr.overall_status == "success"),
            cycles_failed=sum(1 for cr in cycle_results if cr.overall_status != "success"),
            total_files_created=sum(len(cr.execution_result.get("files_created", [])) for cr in cycle_results if cr.execution_result),
            total_files_modified=sum(len(cr.execution_result.get("files_modified", [])) for cr in cycle_results if cr.execution_result),
            total_lines_added=sum(cr.execution_result.get("lines_added", 0) for cr in cycle_results if cr.execution_result),
            health_start=initial_health,
            health_end=final_assessment.framework_health,
            health_improved=final_assessment.framework_health != initial_health,
            all_improvements=[imp for cr in cycle_results for imp in cr.improvements_detected],
            all_blockers=[blk for cr in cycle_results for blk in cr.blockers],
            cycle_results=cycle_results,
            end_time=end_time,
            total_duration_seconds=(end_time - start_time).total_seconds(),
            final_framework_state=final_assessment.dict(),
        )
        
        self.logger.save_artifact("evolution_summary", summary.dict(), 0)
        self.logger.phase_end("Evolution", 0, "complete")
        return summary
