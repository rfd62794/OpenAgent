"""
ExecutorAgent: Executes directives by modifying codebase.

Takes a Directive and applies code changes to the repository.
Handles file creation, modification, and testing.
"""

import json
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any, List

from openagent.src.agents.base_agent import BaseAgent
from openagent.src.models.directive import Directive, CodeChange
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter


class ExecutorAgent(BaseAgent):
    """
    Executor Agent: Applies directives to the codebase.
    
    Transforms high-level directives into concrete file changes.
    Runs tests to verify execution.
    """
    
    EXECUTOR_SYSTEM_PROMPT = """You are an expert code executor specializing in safe, tested code changes.

Your role is to:
1. Take a Directive with specific code changes
2. Apply them to the repository safely
3. Run tests to verify nothing broke
4. Report results (success/failure/blockers)

Key principles:
- Always back up files before modification
- Apply changes in execution order
- Run tests after each change
- Report all errors clearly
- Never modify test files or critical infrastructure unless explicit

Output status in JSON format."""
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "deepseek/deepseek-chat",
    ):
        """Initialize the ExecutorAgent."""
        super().__init__(
            name="executor",
            description="Executes directives by applying code changes",
            system_prompt=self.EXECUTOR_SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> Any:
        """
        Execute the agent via the base class interface.
        
        Expected kwargs:
            directive: Directive to execution
            repository_path: Repo path
            dry_run: bool
        """
        directive = kwargs.get("directive")
        repository_path = kwargs.get("repository_path", ".")
        dry_run = kwargs.get("dry_run", True)
        
        if not directive:
            return {"success": False, "error": "No directive provided to ExecutorAgent"}
            
        return self.execute_directive(directive, repository_path, dry_run=dry_run)
    
    def execute_directive(
        self,
        directive: Directive,
        repository_path: str,
        dry_run: bool = True,
    ) -> Dict[str, Any]:
        """
        Execute a directive.
        
        Args:
            directive: The directive to execute
            repository_path: Path to the repository
            dry_run: If True, show what would happen without doing it
        
        Returns:
            Execution result with status and errors
        """
        repo_path = Path(repository_path)
        
        print(f"\n⚙️  Executing directive {directive.directive_id}...")
        print(f"   Title: {directive.title}")
        print(f"   Changes: {len(directive.code_changes)}")
        
        if dry_run:
            print(f"   [DRY RUN - no changes will be applied]")
        
        results = {
            "directive_id": directive.directive_id,
            "success": True,
            "changes_applied": [],
            "errors": [],
            "test_results": None,
        }
        
        # Determine execution order if not specified
        execution_order = directive.execution_order or [c.file_path for c in directive.code_changes]
        
        # Execute changes in order
        for file_path in execution_order:
            change = next(
                (c for c in directive.code_changes if c.file_path == file_path),
                None
            )
            
            if not change:
                continue
            
            try:
                result = self._apply_code_change(
                    change,
                    repo_path,
                    dry_run=dry_run
                )
                results["changes_applied"].append({
                    "file": file_path,
                    "operation": change.operation,
                    "status": "success" if result["success"] else "failed"
                })
                
                if not result["success"]:
                    results["errors"].append(result["error"])
                    results["success"] = False
            
            except Exception as e:
                results["errors"].append(f"Failed to apply {file_path}: {str(e)}")
                results["success"] = False
        
        # Run tests if execution succeeded
        if results["success"] and not dry_run:
            test_result = self._run_tests(repo_path)
            results["test_results"] = test_result
            results["success"] = test_result["success"]
        
        return results
    
    def _apply_code_change(
        self,
        change: CodeChange,
        repo_path: Path,
        dry_run: bool = True,
    ) -> Dict[str, Any]:
        """Apply a single code change."""
        # Ensure path is relative to repo_path
        relative_path = Path(change.file_path).relative_to('/') if change.file_path.startswith('/') else Path(change.file_path)
        file_path = repo_path / relative_path
        
        print(f"\n   📝 {change.operation}: {change.file_path}")
        
        try:
            if change.operation == "create":
                if file_path.exists():
                    return {
                        "success": False,
                        "error": f"File already exists: {change.file_path}"
                    }
                
                if not dry_run:
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    file_path.write_text(change.code_snippet or "")
                
                return {"success": True}
            
            elif change.operation == "modify":
                if not file_path.exists():
                    return {
                        "success": False,
                        "error": f"File not found: {change.file_path}"
                    }
                
                if not dry_run:
                    current = file_path.read_text()
                    # Simple append for now (in production, use AST-based modification)
                    file_path.write_text(current + "\n\n" + (change.code_snippet or ""))
                
                return {"success": True}
            
            elif change.operation == "delete":
                if not file_path.exists():
                    return {
                        "success": False,
                        "error": f"File not found: {change.file_path}"
                    }
                
                if not dry_run:
                    file_path.unlink()
                
                return {"success": True}
            
            else:
                return {
                    "success": False,
                    "error": f"Unknown operation: {change.operation}"
                }
        
        except Exception as e:
            return {"success": False, "error": f"Exception applying change: {str(e)}"}
    
    def _run_tests(self, repo_path: Path) -> Dict[str, Any]:
        """Run test suite."""
        try:
            # Detect if pytest is available
            result = subprocess.run(
                ["uv", "run", "pytest", "tests/", "-v", "--tb=short"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
