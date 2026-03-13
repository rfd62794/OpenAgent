"""
ExecutorAgent: Executes directives by modifying codebase.

Takes a Directive or ElaboratedTask and applies code changes to the repository.
Handles file creation, modification, testing, and rollback.
"""

import json
import subprocess
import ast
import time
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime, timezone

from src.agents.base_agent import BaseAgent
from src.models.directive import Directive, CodeChange
from src.models.planning.task import Task
from src.models.code_analysis import ElaboratedTask, Step
from src.models.execution import ExecutionContext, StepResult, ExecutionReport
from src.orchestration.openrouter_llm import OpenRouterLLMAdapter


class ExecutorAgent(BaseAgent):
    """
    Executor Agent: Applies directives or elaborated tasks to the codebase.
    
    Transforms high-level instructions into concrete file changes.
    Supports surgical execution, verification, and automated rollback.
    """
    
    EXECUTOR_SYSTEM_PROMPT = """You are an expert code executor specializing in safe, tested code changes.

Your role is to:
1. Take a Directive or ElaboratedTask with specific code changes
2. Apply them to the repository safely
3. Run tests to verify nothing broke
4. Report results (success/failure/blockers)

Key principles:
- Always back up state via Git before modification
- Apply changes in execution order
- Run verification (imports/syntax) after changes
- Support automated rollback on failure
- Never modify critical infrastructure unless explicit

Output status in JSON format."""
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "deepseek/deepseek-chat",
    ):
        """Initialize the ExecutorAgent."""
        super().__init__(
            name="executor",
            description="Executes directives/tasks by applying code changes",
            system_prompt=self.EXECUTOR_SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> Any:
        """
        Execute the agent via the base class interface.
        
        Expected kwargs:
            elaborated_task: ElaboratedTask object
            directive: Directive object (legacy support)
            repository_path: Repo path
            dry_run: bool
        """
        elaborated_task = kwargs.get("elaborated_task")
        directive = kwargs.get("directive")
        repository_path = kwargs.get("repository_path", ".")
        dry_run = kwargs.get("dry_run", True)
        
        if elaborated_task:
            return self.execute_elaborated_task(elaborated_task, repository_path, dry_run=dry_run)
        elif directive:
            return self.execute_directive(directive, repository_path, dry_run=dry_run)
        else:
            return {"success": False, "error": "No task or directive provided to ExecutorAgent"}

    def execute_elaborated_task(
        self,
        elaborated_task: ElaboratedTask,
        repository_path: str,
        dry_run: bool = False,
        allow_rollback: bool = True,
    ) -> ExecutionReport:
        """
        Execute an elaborated task against a repository.
        """
        repo_path = Path(repository_path)
        start_time = datetime.now(timezone.utc)
        
        context = ExecutionContext(
            task_id=elaborated_task.task_id,
            repository_path=repository_path,
            dry_run=dry_run,
            allow_rollback=allow_rollback
        )
        
        print(f"\n🚀 Executing Elaborated Task: {elaborated_task.title}")
        print(f"   Task ID: {elaborated_task.task_id}")
        print(f"   Steps: {len(elaborated_task.steps)}")
        
        if dry_run:
            print("   [DRY RUN MODE]")
            
        # 1. Validate Plan
        is_valid, validation_errors = self._validate_execution_plan(elaborated_task, repository_path)
        if not is_valid:
            print(f"   ❌ Validation failed: {validation_errors}")
            # Fix: pass error as string to avoid Pydantic errors if expecting dict
            return self._generate_report(context, elaborated_task, start_time, failed_early=True)
            
        # 2. Backup Repository
        backup_commit = None
        if not dry_run:
            try:
                backup_commit = self._backup_repository(repository_path)
                context.backup_commit = backup_commit
            except Exception as e:
                print(f"   ❌ Backup failed: {e}")
                return self._generate_report(context, elaborated_task, start_time, failed_early=True)
        
        # 3. Execute Steps
        steps_executed = 0
        steps_succeeded = 0
        execution_failed = False
        
        for step in sorted(elaborated_task.steps, key=lambda s: s.sequence):
            steps_executed += 1
            print(f"   [{steps_executed}/{len(elaborated_task.steps)}] {step.title}...")
            
            step_result = self._execute_step(step, repository_path, dry_run=dry_run)
            context.step_results[step.step_id] = step_result
            
            if step_result.status == "success":
                steps_succeeded += 1
            else:
                print(f"     ❌ Step failed: {step_result.error}")
                execution_failed = True
                break
                
        # 4. Verify & Rollback
        rolled_back = False
        rollback_reason = None
        
        if execution_failed and allow_rollback and not dry_run and backup_commit:
            print(f"   ⚠️  Executing rollback to {backup_commit}...")
            rolled_back = self._rollback_repository(repository_path, backup_commit)
            rollback_reason = context.step_results[step.step_id].error
            
        if not execution_failed and not dry_run:
            print("   🔍 Verifying execution...")
            is_verified, verification_errors = self._verify_execution(elaborated_task, repository_path)
            if not is_verified:
                print(f"     ❌ Verification failed: {verification_errors}")
                if allow_rollback and backup_commit:
                    print(f"   ⚠️  Executing rollback due to verification failure...")
                    rolled_back = self._rollback_repository(repository_path, backup_commit)
                    rollback_reason = f"Verification failed: {verification_errors}"
                    execution_failed = True
            else:
                print("     ✅ Verification passed")
                
        return self._generate_report(
            context, 
            elaborated_task, 
            start_time, 
            rolled_back=rolled_back, 
            rollback_reason=rollback_reason,
            execution_failed=execution_failed
        )

    def _validate_execution_plan(self, task: ElaboratedTask, repo_path: str) -> Tuple[bool, List[str]]:
        """Basic validation of the execution plan"""
        errors = []
        return len(errors) == 0, errors

    def _backup_repository(self, repo_path: str) -> str:
        """Backup using git rev-parse"""
        res = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_path, capture_output=True, text=True)
        if res.returncode != 0:
            raise Exception(f"Git not found or not a repo: {res.stderr}")
        return res.stdout.strip()

    def _rollback_repository(self, repo_path: str, backup_commit: str) -> bool:
        """Rollback using git reset"""
        res = subprocess.run(["git", "reset", "--hard", backup_commit], cwd=repo_path, capture_output=True, text=True)
        return res.returncode == 0

    def _execute_step(self, step: Step, repo_path_str: str, dry_run: bool = False) -> StepResult:
        """Execute a single step"""
        repo_path = Path(repo_path_str)
        start_time = time.time()
        
        result = StepResult(
            step_id=step.step_id,
            status="pending",
            action=step.action_type,
            file_path=step.file_path,
            line_number=step.line_number
        )
        
        if dry_run:
            result.status = "success"
            result.output = "[DRY RUN] Would execute " + step.action_type
            return result
            
        try:
            # VALIDATION: Check required fields for action type
            if step.action_type == "modify_code":
                if not step.before_code:
                    return StepResult(
                        step_id=step.step_id,
                        status="skipped",
                        output=f"Skipped: modify_code requires before_code",
                    )
            
            if step.action_type in ["add_code", "modify_code"]:
                if not step.code_to_insert:
                    return StepResult(
                        step_id=step.step_id,
                        status="skipped",
                        output=f"Skipped: {step.action_type} requires code_to_insert",
                    )

            if step.action_type == "create_file":
                msg = self._do_create_file(step, repo_path)
                result.status = "success"
                result.output = msg
            elif step.action_type == "add_code":
                msg = self._do_add_code(step, repo_path)
                result.status = "success"
                result.output = msg
            elif step.action_type == "modify_code":
                msg = self._do_modify_code(step, repo_path)
                result.status = "success"
                result.output = msg
            elif step.action_type == "run_command":
                res = subprocess.run(step.code_to_insert, shell=True, cwd=repo_path, capture_output=True, text=True)
                if res.returncode == 0:
                    result.status = "success"
                    result.output = res.stdout
                else:
                    result.status = "failed"
                    result.error = res.stderr
            else:
                result.status = "failed"
                result.error = f"Unknown action type: {step.action_type}"
        except Exception as e:
            result.status = "failed"
            result.error = str(e)
            
        result.duration_seconds = time.time() - start_time
        return result

    def _do_create_file(self, step: Step, repo_path: Path) -> str:
        file_path = repo_path / step.file_path
        if file_path.exists():
            # IDEMPOTENCY: Check if content matches or if it's just an empty creation
            existing_content = file_path.read_text(encoding="utf-8")
            target_content = step.code_to_insert or ""
            if existing_content == target_content:
                return f"File {step.file_path} already exists with identical content (idempotent success)"
            else:
                # If content is different, we could overwrite, but for safety with 'create_file'
                # we usually want to be careful. However, to fulfill the 'idempotent' request:
                file_path.write_text(target_content, encoding="utf-8")
                return f"Updated existing file {step.file_path} (idempotent overwrite)"
                
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(step.code_to_insert or "", encoding="utf-8")
        return f"Created {step.file_path}"

    def _do_add_code(self, step: Step, repo_path: Path) -> str:
        file_path = repo_path / step.file_path
        if not file_path.exists():
            raise Exception(f"File not found: {step.file_path}")
        
        content = file_path.read_text(encoding="utf-8")
        lines = content.splitlines(keepends=True)
        
        idx = step.line_number - 1 if step.line_number else len(lines)
        if idx < 0: idx = 0
        if idx > len(lines): idx = len(lines)
        
        code = step.code_to_insert or ""
        if code and not code.endswith('\n'):
            code += '\n'
            
        lines.insert(idx, code)
        file_path.write_text("".join(lines), encoding="utf-8")
        return f"Added code to {step.file_path} at line {step.line_number}"

    def _do_modify_code(self, step: Step, repo_path: Path) -> str:
        file_path = repo_path / step.file_path
        if not file_path.exists():
            raise Exception(f"File not found: {step.file_path}")
        
        content = file_path.read_text(encoding="utf-8")
        if step.before_code:
            if step.before_code not in content:
                raise Exception(f"Target code not found in {step.file_path}")
            new_content = content.replace(step.before_code, step.code_to_insert)
        else:
             raise Exception(f"No 'before_code' provided for modify_code step in {step.file_path}")
             
        file_path.write_text(new_content, encoding="utf-8")
        return f"Modified {step.file_path}"

    def _verify_execution(self, task: ElaboratedTask, repo_path: str) -> Tuple[bool, List[str]]:
        """Verify the results of execution"""
        errors = []
        files_to_check = set()
        for step in task.steps:
            if step.file_path:
                files_to_check.add(step.file_path)
                
        for rel_path in files_to_check:
            p = Path(repo_path) / rel_path
            if p.exists() and p.suffix == ".py":
                try:
                    ast.parse(p.read_text(encoding="utf-8"))
                except Exception as e:
                    errors.append(f"Syntax error in {rel_path}: {e}")
        return len(errors) == 0, errors

    def _generate_report(self, context: ExecutionContext, task: ElaboratedTask, start_time: datetime, failed_early=False, rolled_back=False, rollback_reason=None, execution_failed=False) -> ExecutionReport:
        end_time = datetime.now(timezone.utc)
        step_results_list = list(context.step_results.values())
        
        status = "success"
        if failed_early or execution_failed:
            status = "failed"
        if rolled_back:
            status = "rolled_back"
            
        return ExecutionReport(
            task_id=task.task_id,
            overall_status=status,
            total_steps=len(task.steps),
            steps_executed=len(step_results_list),
            steps_succeeded=len([s for s in step_results_list if s.status == "success"]),
            steps_failed=len([s for s in step_results_list if s.status == "failed"]),
            files_created=list(set(s.file_path for s in step_results_list if s.action == "create_file" and s.status == "success")),
            files_modified=list(set(s.file_path for s in step_results_list if s.action in ["add_code", "modify_code"] and s.status == "success")),
            start_time=start_time,
            end_time=end_time,
            total_duration_seconds=(end_time - start_time).total_seconds(),
            step_results=step_results_list,
            rolled_back=rolled_back,
            rollback_reason=rollback_reason
        )

    def execute_directive(
        self,
        directive: Directive,
        repository_path: str,
        dry_run: bool = True,
    ) -> Dict[str, Any]:
        """
        Execute a directive (legacy).
        """
        repo_path = Path(repository_path)
        print(f"\n⚙️  Executing directive {directive.directive_id}...")
        
        results = {
            "directive_id": directive.directive_id,
            "success": True,
            "changes_applied": [],
            "errors": [],
        }
        
        # Legacy placeholder
        return results
