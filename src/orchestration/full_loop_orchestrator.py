"""
FullLoopOrchestrator: Complete autonomous evolution loop.

Chains: Audit → Plan → Elaborate → Execute → Verify → Loop

This is the core engine for autonomous self-improvement.
"""

import time
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict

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
# DirectiveGeneratorAgent is now managed by AgentFactory


class FullLoopOrchestrator:
    """
    Complete autonomous evolution loop.
    
    Manages multi-cycle autonomous self-improvement with error handling,
    rollback recovery, and comprehensive reporting.
    """
    
    def __init__(self, verbose: bool = True, logs_dir: str = "logs"):
        """Initialize the full loop orchestrator"""
        self.verbose = verbose
        self.logger = get_logger(logs_dir)
        self.agents = get_agents()
        self.self_auditor = self.agents["self_auditor"]
        self.designer = self.agents.get("designer")  # DesignerAgent
        self.elaborator = self.agents["elaborator"]
        self.executor = ExecutorAgent()
        self.verifier = VerificationAgent()
        self.granular_orchestrator = GranularPlanningOrchestrator()
        self.analyzer = PythonProjectAnalyzer
        self.directive_generator = self.agents.get("directive_generator")
    
    def _log(self, message: str, level: str = "info"):
        """Log a message if verbose"""
        if self.verbose:
            prefix = "   " if level == "detail" else ""
            symbol = "   " if level == "detail" else "•"
            print(f"{prefix}{symbol} {message}")
    
    def evolve_one_cycle(
        self,
        repository_path: str,
        cycle_number: int,
    ) -> CycleResult:
        """
        Execute one complete evolution cycle.
        
        Audit → Plan → Elaborate → Execute → Verify → Report
        
        Args:
            repository_path: Path to repository
            cycle_number: Which cycle this is
        
        Returns:
            CycleResult with all details
        """
        
        cycle_start = time.time()
        cycle_start_cost = _cost_tracker.total_cost
        
        self._log(f"\n{'='*60}")
        self._log(f"EVOLUTION CYCLE {cycle_number}")
        self._log(f"{'='*60}", level="detail")
        
        cycle_result = CycleResult(cycle_number=cycle_number)
        
        try:
            # PHASE 1: AUDIT
            # ================================================================
            self._log(f"\n[Phase 1/5] Self-Audit")
            self.logger.phase_start("Self-Audit", cycle_number)
            
            assessment = self.self_auditor.audit_framework(repository_path)
            cycle_result.audit_result = assessment.dict()
            cycle_result.framework_health_before = assessment.framework_health
            
            self.logger.save_artifact(f"assessment_{cycle_number}", assessment.dict(), cycle_number)
            
            self._log(f"Framework health: {assessment.framework_health}", level="detail")
            self._log(
                f"Top priority: {assessment.v03_recommended_features[0] if assessment.v03_recommended_features else 'None'}",
                level="detail"
            )
            
            # Check if framework is at optimal state
            if not assessment.v03_recommended_features:
                self._log("✓ Framework at optimal state. No more improvements recommended.")
                self.logger.phase_end("Self-Audit", cycle_number, "optimal")
                cycle_result.overall_status = "success"
                cycle_result.next_priority = None
                return cycle_result
            
            self.logger.phase_end("Self-Audit", cycle_number, "success")

            # PHASE 2: DESIGN
            # ================================================================
            self._log(f"\n[Phase 2/5] Strategic Planning")
            self.logger.phase_start("Planning", cycle_number)
            
            # Read feedback from last directive
            feedback = self.read_directive_feedback()
            if feedback and "No directives executed" not in feedback:
                self._log("Found feedback from previous cycle", level="detail")

            # For now, use SelfAuditResult to inform design
            # (In production, would use dedicated DesignerAgent)
            roadmap = self._design_from_audit(assessment, repository_path, feedback=feedback)
            cycle_result.plan_result = roadmap.dict()
            
            self.logger.save_artifact(f"roadmap_{cycle_number}", roadmap.dict(), cycle_number)
            self._log(f"Designed roadmap: {len(roadmap.phases)} phases, {len(roadmap.tasks)} tasks", level="detail")
            self.logger.phase_end("Planning", cycle_number, "success")
            
            # PHASE 3: ELABORATE (Surgical)
            # ================================================================
            self._log(f"\n[Phase 3/5] Task Elaboration (Surgical)")
            
            analyzer = self.analyzer(repository_path)
            codebase_map = analyzer.analyze(verbose=False)
            
            elaborated_tasks = []
            for task in roadmap.tasks:
                # PASS 1: Blueprint (Skeleton generation)
                skeletons = self.elaborator.blueprint_task(task, verbose=self.verbose)
                
                if not skeletons:
                    raise Exception(f"Failed to blueprint task: {task.title}")
                
                # PASS 2: Flesh Out (Atomic step generation)
                steps = []
                total_minutes = 0
                for skeleton in skeletons:
                    detail = self.elaborator.flesh_out_step(
                        skeleton=skeleton,
                        codebase_map=codebase_map,
                        task_context={"title": task.title, "description": task.description},
                        verbose=self.verbose
                    )
                    
                    # Assemble Step model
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
                
                # ASSEMBLE: ElaboratedTask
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
            
            self._log(f"Elaborated {len(elaborated_tasks)} tasks into {sum(len(t.steps) for t in elaborated_tasks)} steps", level="detail")
            
            # Select first task for execution
            if not elaborated_tasks:
                raise Exception("No tasks to execute")
            
            task_to_execute = elaborated_tasks[0]
            cycle_result.task_executed = task_to_execute.title
            
            # PHASE 4: EXECUTE
            # ================================================================
            self._log(f"\n[Phase 4/5] Execution: {task_to_execute.title}")
            self.logger.phase_start("Execution", cycle_number)
            
            execution_report = self.executor.execute_elaborated_task(
                elaborated_task=task_to_execute,
                repository_path=repository_path,
                dry_run=False,
                allow_rollback=True,
            )
            cycle_result.execution_result = execution_report.dict()
            
            self.logger.save_artifact(f"execution_{cycle_number}", execution_report.dict(), cycle_number)
            
            if execution_report.overall_status != "success":
                self._log(f"✗ Execution failed: {execution_report.overall_status}", level="detail")
                self.logger.phase_end("Execution", cycle_number, f"failed: {execution_report.overall_status}")
                cycle_result.overall_status = "failed"
                cycle_result.blockers = [
                    f"Execution failed at step: {sr.step_id}"
                    for sr in execution_report.step_results
                    if sr.status == "failed"
                ]
                return cycle_result
            
            self.logger.phase_end("Execution", cycle_number, "success")
            self._log(f"✓ Execution successful: {execution_report.steps_executed}/{execution_report.total_steps} steps", level="detail")
            self._log(f"Files created: {len(execution_report.files_created)}, modified: {len(execution_report.files_modified)}", level="detail")
            
            # PHASE 5: VERIFY
            # ================================================================
            self._log(f"\n[Phase 5/5] Verification")
            self.logger.phase_start("Verification", cycle_number)
            
            # Re-audit to see improvements
            assessment_after = self.self_auditor.audit_framework(repository_path)
            cycle_result.framework_health_after = assessment_after.framework_health
            # Note: We keep the old audit_result for comparison in verifier if needed
            
            # Verify improvements
            verification = self.verifier.verify_execution(
                repository_path=repository_path,
                before_assessment=assessment,
                after_assessment=assessment_after,
            )
            # CycleResult model has dynamic verification_result
            cycle_result.verification_result = verification # verification might be dict or model
            
            # Safely handle verification which is usually a dict from VerificationAgent
            if hasattr(verification, 'get'):
                cycle_result.improvements_detected = verification.get("improvements", [])
                cycle_result.regressions_detected = verification.get("regressions", [])
            
            self._log(f"Health trajectory: {assessment.framework_health} → {assessment_after.framework_health}", level="detail")
            
            for improvement in cycle_result.improvements_detected:
                self._log(f"✓ {improvement}", level="detail")
            
            for regression in cycle_result.regressions_detected:
                self._log(f"✗ {regression}", level="detail")
            
            # Determine next priority
            if assessment_after.v03_recommended_features:
                cycle_result.next_priority = assessment_after.v03_recommended_features[0]
                self._log(f"Next priority: {cycle_result.next_priority}", level="detail")
            else:
                self._log("No more recommendations. Framework at optimal state.", level="detail")
            
            cycle_result.overall_status = "success"
            self.logger.phase_end("Verification", cycle_number, "success")
            
        except Exception as e:
            self._log(f"✗ Cycle failed with error: {str(e)}")
            self.logger.step(f"cycle_{cycle_number}", f"Error: {str(e)}", level="error")
            cycle_result.overall_status = "failed"
            cycle_result.blockers.append(str(e))
        
        finally:
            # Record timing
            cycle_result.duration_seconds = time.time() - cycle_start
            
            # Record cost
            cycle_end_cost = _cost_tracker.total_cost
            cycle_cost = cycle_end_cost - cycle_start_cost
            
            self.logger.log_with_cost(
                "INFO",
                f"Cycle {cycle_number} completed. Duration: {cycle_result.duration_seconds:.1f}s",
                {"cycle_cost_usd": round(cycle_cost, 6), "total_cost_usd": round(cycle_end_cost, 6)}
            )
            self._log(f"\nCycle duration: {cycle_result.duration_seconds:.1f}s | Cost: ${cycle_cost:.6f}", level="detail")
        
        # After elaboration, generate directive for manual review/records
        if elaborated_tasks and self.directive_generator:
            task_to_execute = elaborated_tasks[0]
            directive = self.directive_generator.generate_directive(
                directive_number=cycle_number,
                task_title=task_to_execute.title,
                elaborated_task=task_to_execute.dict(),
                codebase_map=codebase_map,
            )
            
            if self.verbose:
                print(f"   📄 Directive generated: logs/directives/directive_{cycle_number}.md")

        return cycle_result

    def read_directive_feedback(self) -> str:
        """Read feedback from directive executions"""
        from src.analysis.directive_tracker import DirectiveTracker
        tracker = DirectiveTracker()
        return tracker.generate_feedback_report()
    
    def _design_from_audit(self, assessment, repository_path: str, feedback: Optional[str] = None) -> Roadmap:
        """
        Create a roadmap from audit assessment.
        
        Uses DesignerAgent with file awareness and feedback.
        """
        if self.designer:
            # Load inventory for file awareness
            self.designer.load_file_inventory(repository_path)
            
            # Constraints can include feedback
            constraints = {}
            if feedback:
                constraints["previous_cycle_feedback"] = feedback

            # Try to generate roadmap using DesignerAgent
            res = self.designer.generate_roadmap(assessment, constraints=constraints)
            
            if res.get("success"):
                return Roadmap(**res["roadmap_data"])
            else:
                self._log(f"  ⚠️  DesignerAgent failed: {res.get('error')}", level="detail")
                self._log("  Falling back to static roadmap generation", level="detail")
        
        # Fallback static roadmap (optimized logic)
        top_feature = assessment.v03_recommended_features[0] if assessment.v03_recommended_features else "Generic Improvement"
        
        roadmap_data = {
            "roadmap_id": f"roadmap_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}",
            "source_assessment": getattr(assessment, 'self_audit_id', getattr(assessment, 'assessment_id', 'manual_audit')),
            "goals": [
                {
                    "goal_id": "goal_001",
                    "title": f"Implement {top_feature}",
                    "description": f"Add {top_feature} capability to framework",
                    "status": "planned",
                    "priority": "high",
                    "success_criteria": [f"{top_feature} fully integrated"],
                    "related_phases": ["phase_001"],
                }
            ],
            "phases": [
                {
                    "phase_id": "phase_001",
                    "phase_number": 1,
                    "title": "Implementation",
                    "description": f"Implement {top_feature}",
                    "goal_id": "goal_001",
                    "status": "planned",
                    "priority": 1,
                    "timeline": {"estimated_days": 1},
                    "milestones": ["ms_001"],
                    "entry_criteria": [],
                    "exit_criteria": ["Feature implemented and tested"],
                    "dependencies": [],
                    "risk_level": "medium",
                }
            ],
            "milestones": [
                {
                    "milestone_id": "ms_001",
                    "title": f"{top_feature} Implementation",
                    "description": f"Complete implementation of {top_feature}",
                    "phase_id": "phase_001",
                    "sequence": 1,
                    "status": "pending",
                    "deliverables": [f"{top_feature} module"],
                    "acceptance_criteria": ["Module created", "Tests pass"],
                    "effort_estimate": {
                        "best_case_hours": 1,
                        "likely_hours": 2,
                        "worst_case_hours": 4,
                    },
                    "dependencies": [],
                    "validation_method": "integration_test",
                }
            ],
            "tasks": [
                {
                    "task_id": "task_001",
                    "title": f"Create {top_feature} Module",
                    "description": f"Implement {top_feature} with full integration",
                    "milestone_id": "ms_001",
                    "sequence": 1,
                    "status": "pending",
                    "task_type": "code",
                    "file_paths": ["."],
                    "effort_estimate": {
                        "best_case_minutes": 60,
                        "likely_minutes": 120,
                        "worst_case_minutes": 240,
                    },
                    "dependencies": [],
                    "acceptance_criteria": ["Code written", "Tests pass", "No regressions"],
                }
            ],
            "summary": {
                "total_goals": 1,
                "total_phases": 1,
                "total_milestones": 1,
                "total_tasks": 1,
                "estimated_effort_days": 1,
                "critical_path_days": 1,
                "risk_level": "medium",
                "total_effort_minutes": 120,
            }
        }
        
        return Roadmap(**roadmap_data)
    
    def evolve_autonomous(
        self,
        repository_path: str,
        max_cycles: int = 5,
    ) -> EvolutionSummary:
        """
        Run autonomous evolution for multiple cycles.
        
        Args:
            repository_path: Path to repository
            max_cycles: Maximum cycles to run
        
        Returns:
            EvolutionSummary with all cycle results
        """
        
        self._log(f"\n{'='*60}")
        self._log(f"AUTONOMOUS EVOLUTION")
        self._log(f"Max cycles: {max_cycles}")
        self._log(f"{'='*60}")
        
        self.logger.phase_start("Evolution", 0)
        
        start_time = datetime.now(timezone.utc)
        cycle_results = []
        
        # Get initial state
        initial_assessment = self.self_auditor.audit_framework(repository_path)
        initial_health = initial_assessment.framework_health
        
        for cycle_num in range(1, max_cycles + 1):
            cycle_result = self.evolve_one_cycle(repository_path, cycle_num)
            cycle_results.append(cycle_result)
            
            # Check if we should continue
            if cycle_result.overall_status != "success":
                self._log(f"\n⚠️  Cycle {cycle_num} failed. Stopping evolution.")
                break
            
            if not cycle_result.next_priority:
                self._log(f"\n✓ Framework at optimal state after cycle {cycle_num}. Stopping evolution.")
                break
            
            self._log(f"\nContinuing to cycle {cycle_num + 1}...")
        
        # Get final state
        final_assessment = self.self_auditor.audit_framework(repository_path)
        final_health = final_assessment.framework_health
        
        # Calculate summary
        end_time = datetime.now(timezone.utc)
        total_files_created = sum(len(cr.execution_result.get("files_created", [])) for cr in cycle_results)
        total_files_modified = sum(len(cr.execution_result.get("files_modified", [])) for cr in cycle_results)
        total_lines_added = sum(cr.execution_result.get("lines_added", 0) for cr in cycle_results)
        
        all_improvements = []
        all_blockers = []
        for cr in cycle_results:
            all_improvements.extend(cr.improvements_detected)
            all_blockers.extend(cr.blockers)
        
        summary = EvolutionSummary(
            total_cycles=max_cycles,
            cycles_completed=len(cycle_results),
            cycles_successful=sum(1 for cr in cycle_results if cr.overall_status == "success"),
            cycles_failed=sum(1 for cr in cycle_results if cr.overall_status != "success"),
            total_files_created=total_files_created,
            total_files_modified=total_files_modified,
            total_lines_added=total_lines_added,
            health_start=initial_health,
            health_end=final_health,
            health_improved=final_health != initial_health,
            all_improvements=all_improvements,
            all_blockers=all_blockers,
            cycle_results=cycle_results,
            end_time=end_time,
            total_duration_seconds=(end_time - start_time).total_seconds(),
            final_framework_state=final_assessment.dict(),
        )
        
        # Save final summary
        self.logger.save_artifact("evolution_summary", summary.dict(), 0)
        self.logger.phase_end("Evolution", 0, "complete")
        
        # Print summary
        self._log(f"\n{'='*60}")
        self._log(f"EVOLUTION SUMMARY")
        self._log(f"{'='*60}")
        self._log(f"Cycles: {summary.cycles_completed}/{summary.total_cycles}", level="detail")
        self._log(f"Success: {summary.cycles_successful}, Failed: {summary.cycles_failed}", level="detail")
        self._log(f"Health: {summary.health_start} → {summary.health_end}", level="detail")
        self._log(f"Files created: {summary.total_files_created}, modified: {summary.total_files_modified}", level="detail")
        self._log(f"Lines added: {summary.total_lines_added}", level="detail")
        self._log(f"Duration: {summary.total_duration_seconds:.1f}s", level="detail")
        
        if summary.all_improvements:
            self._log(f"\nImprovements:", level="detail")
            for imp in summary.all_improvements:
                self._log(f"  ✓ {imp}", level="detail")
        
        if summary.all_blockers:
            self._log(f"\nBlockers:", level="detail")
            for blocker in summary.all_blockers:
                self._log(f"  ✗ {blocker}", level="detail")
        
        return summary
    
    def save_evolution_summary(
        self,
        summary: EvolutionSummary,
        output_path: str,
    ) -> str:
        """Save evolution summary to JSON"""
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(
            json.dumps(summary.dict(), indent=2, default=str)
        )
        
        return str(output_file)
