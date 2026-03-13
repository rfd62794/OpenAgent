# Autonomous Execution Layer
## Phase 6: Execute Elaborated Tasks

**Version**: 1.0  
**Date**: March 12, 2026  
**Status**: Architecture Phase  
**Purpose**: Enable ExecutorAgent to safely apply elaborated tasks to codebase with verification and rollback

---

## EXECUTIVE SUMMARY

The **Autonomous Execution Layer** completes the loop:

```
Audit → Design → Elaborate → EXECUTE → Verify → Loop
```

ExecutorAgent now receives ElaboratedTask (concrete steps with file:line refs) and:
1. **Validates** the execution plan
2. **Backs up** the repository
3. **Executes** steps in order
4. **Verifies** each step succeeded
5. **Rolls back** on failure
6. **Reports** results

---

## PART 1: EXECUTION PIPELINE

### 1.1 Input: ElaboratedTask

```json
{
  "task_id": "task_001_001_001",
  "title": "Implement ConsensusProtocol Model",
  "steps": [
    {
      "step_id": "step_1",
      "sequence": 1,
      "title": "Create src/models/consensus.py",
      "action_type": "create_file",
      "file_path": "src/models/consensus.py",
      "code_to_insert": "# Consensus protocol models\n...",
      "estimated_minutes": 5,
      "success_criteria": ["File created", "No syntax errors"]
    },
    {
      "step_id": "step_2",
      "sequence": 2,
      "title": "Add imports",
      "action_type": "add_code",
      "file_path": "src/models/consensus.py",
      "line_number": 1,
      "code_to_insert": "from enum import Enum\nfrom pydantic import BaseModel",
      "success_criteria": ["Imports added"]
    },
    ...
  ]
}
```

### 1.2 Execution Flow

```
[1] VALIDATE
    ├─ Check all file paths exist or creatable
    ├─ Check line numbers valid
    ├─ Verify no circular dependencies
    └─ Detect conflicts with existing code

[2] BACKUP
    ├─ Git stash current changes (if any)
    ├─ Create backup branch (optional)
    └─ Record baseline commit

[3] EXECUTE (for each step in sequence)
    ├─ Read current file state
    ├─ Validate insertion point
    ├─ Apply code change
    ├─ Validate syntax
    ├─ Continue to next step
    └─ On failure → ROLLBACK

[4] VERIFY (after all steps)
    ├─ Run imports check (can all modules be imported?)
    ├─ Run tests (pytest if test_* files exist)
    ├─ Check no syntax errors
    └─ Confirm success criteria met

[5] REPORT
    ├─ Log all changes
    ├─ Report success/failure
    ├─ Suggest next steps
    └─ Clean up backups if successful

[6] ROLLBACK (if any step fails)
    ├─ Restore from backup
    ├─ Git reset --hard
    └─ Report what failed
```

---

## PART 2: EXECUTION MODELS

### 2.1 ExecutionContext

```python
class ExecutionContext:
  """Context for a single execution"""
  
  task_id: str
  repository_path: str
  
  # State tracking
  step_results: Dict[str, StepResult]
  overall_status: str  # "pending" | "running" | "success" | "failed" | "rolled_back"
  
  # Backup info
  backup_commit: str  # Git commit hash before execution
  backup_branch: str  # Git branch name for backup
  
  # Timing
  start_time: datetime
  end_time: Optional[datetime]
  
  # Safety
  dry_run: bool = False
  allow_rollback: bool = True
```

### 2.2 StepResult

```python
class StepResult:
  """Result of executing a single step"""
  
  step_id: str
  status: str  # "pending" | "success" | "failed" | "skipped"
  
  # Execution details
  action: str
  file_path: Optional[str]
  line_number: Optional[int]
  
  # Results
  output: str  # What happened
  error: Optional[str]  # If failed
  
  # Validation
  success_criteria_met: bool
  validation_errors: List[str]
  
  # Timing
  duration_seconds: float
  
  # Rollback info
  rollback_required: bool = False
  rollback_action: Optional[str]
```

### 2.3 ExecutionReport

```python
class ExecutionReport:
  """Final report of task execution"""
  
  task_id: str
  overall_status: str
  
  # Summary
  total_steps: int
  steps_executed: int
  steps_succeeded: int
  steps_failed: int
  
  # Changes
  files_created: List[str]
  files_modified: List[str]
  lines_added: int
  lines_removed: int
  
  # Verification
  imports_valid: bool
  tests_passed: bool
  no_syntax_errors: bool
  
  # Timeline
  start_time: datetime
  end_time: datetime
  total_duration_seconds: float
  
  # Details
  step_results: List[StepResult]
  
  # Rollback info
  rolled_back: bool = False
  rollback_reason: Optional[str]
```

---

## PART 3: EXECUTOR AGENT ENHANCEMENTS

### 3.1 New Methods

```python
class ExecutorAgent:
  
  def execute_elaborated_task(
    self,
    elaborated_task: ElaboratedTask,
    repository_path: str,
    dry_run: bool = False,
    allow_rollback: bool = True,
  ) -> ExecutionReport:
    """
    Execute an elaborated task against a repository.
    
    Args:
      elaborated_task: Concrete steps with file:line refs
      repository_path: Path to repo
      dry_run: If True, show what would happen without doing it
      allow_rollback: If True, rollback on failure
    
    Returns:
      ExecutionReport with results
    """
  
  def _validate_execution_plan(
    self,
    elaborated_task: ElaboratedTask,
    repository_path: str,
  ) -> Tuple[bool, List[str]]:
    """
    Validate the execution plan before running.
    
    Checks:
    - All file paths valid
    - All line numbers valid
    - No conflicts with existing code
    - No circular dependencies
    
    Returns:
      (is_valid, list of errors)
    """
  
  def _backup_repository(
    self,
    repository_path: str,
  ) -> str:
    """
    Backup repository before execution.
    
    Uses git stash + branch strategy.
    
    Returns:
      Backup commit hash for rollback
    """
  
  def _execute_step(
    self,
    step: Step,
    repository_path: str,
    dry_run: bool = False,
  ) -> StepResult:
    """
    Execute a single step.
    
    Handles:
    - create_file: Create new file
    - add_code: Insert code at line
    - modify_code: Replace code
    - run_command: Execute shell command
    - review: Manual review gate
    """
  
  def _verify_execution(
    self,
    elaborated_task: ElaboratedTask,
    repository_path: str,
  ) -> Tuple[bool, List[str]]:
    """
    Verify execution succeeded.
    
    Checks:
    - All imports valid (can import the modules?)
    - Tests pass (pytest on new files)
    - No syntax errors (ast.parse)
    - Success criteria met
    
    Returns:
      (all_good, list of issues)
    """
  
  def _rollback_repository(
    self,
    repository_path: str,
    backup_commit: str,
  ) -> bool:
    """
    Rollback repository to backup state.
    
    Uses git reset --hard
    
    Returns:
      True if rollback succeeded
    """
```

### 3.2 Step Execution Details

**create_file**:
```python
def execute_create_file(
  self,
  step: Step,
  repo_path: Path,
) -> StepResult:
  file_path = repo_path / step.file_path
  
  # Validate
  if file_path.exists():
    return StepResult(
      step_id=step.step_id,
      status="failed",
      error=f"File already exists: {step.file_path}"
    )
  
  # Create
  file_path.parent.mkdir(parents=True, exist_ok=True)
  file_path.write_text(step.code_to_insert or "")
  
  # Validate
  try:
    ast.parse(file_path.read_text())
    return StepResult(step_id=step.step_id, status="success")
  except SyntaxError as e:
    return StepResult(
      step_id=step.step_id,
      status="failed",
      error=f"Syntax error: {str(e)}"
    )
```

**add_code**:
```python
def execute_add_code(
  self,
  step: Step,
  repo_path: Path,
) -> StepResult:
  file_path = repo_path / step.file_path
  
  # Validate file exists
  if not file_path.exists():
    return StepResult(
      step_id=step.step_id,
      status="failed",
      error=f"File not found: {step.file_path}"
    )
  
  # Read current content
  current = file_path.read_text()
  lines = current.split('\n')
  
  # Validate line number
  if step.line_number > len(lines):
    return StepResult(
      step_id=step.step_id,
      status="failed",
      error=f"Line {step.line_number} out of range"
    )
  
  # Insert code
  lines.insert(step.line_number, step.code_to_insert)
  new_content = '\n'.join(lines)
  
  # Validate syntax
  try:
    ast.parse(new_content)
    file_path.write_text(new_content)
    return StepResult(step_id=step.step_id, status="success")
  except SyntaxError as e:
    return StepResult(
      step_id=step.step_id,
      status="failed",
      error=f"Syntax error: {str(e)}"
    )
```

**run_command**:
```python
def execute_run_command(
  self,
  step: Step,
  repo_path: Path,
) -> StepResult:
  import subprocess
  
  try:
    result = subprocess.run(
      step.code_to_insert,
      shell=True,
      cwd=repo_path,
      capture_output=True,
      text=True,
      timeout=30
    )
    
    if result.returncode == 0:
      return StepResult(
        step_id=step.step_id,
        status="success",
        output=result.stdout
      )
    else:
      return StepResult(
        step_id=step.step_id,
        status="failed",
        error=result.stderr
      )
  except Exception as e:
    return StepResult(
      step_id=step.step_id,
      status="failed",
      error=str(e)
    )
```

---

## PART 4: SAFETY MECHANISMS

### 4.1 Dry Run Mode

When `dry_run=True`:
- Validate plan but don't execute
- Show what would happen
- No files modified
- No commits made
- Can review before committing

### 4.2 Backup Strategy

Before execution:
```bash
# 1. Stash any uncommitted changes
git stash

# 2. Record baseline
backup_commit = git rev-parse HEAD

# 3. Create backup branch
git checkout -b backup-{timestamp}

# 4. Execute on main branch
git checkout main
# ... apply changes ...

# 5. On success: delete backup branch
# On failure: git reset --hard backup_commit
```

### 4.3 Validation Gates

**Before execution**:
- File paths exist or creatable
- Line numbers in valid range
- No syntax errors in code snippets
- No circular dependencies

**After execution**:
- Can import all modified modules
- Tests pass (pytest)
- No new syntax errors
- All success criteria met

### 4.4 Rollback Strategy

If any step fails:
```
git reset --hard {backup_commit}
git stash pop  (restore original changes if any)
Report error + which step failed
```

---

## PART 5: INTEGRATION WITH VERIFICATION AGENT

After execution:

```python
execution_report = executor_agent.execute_elaborated_task(...)

if execution_report.overall_status == "success":
  # Run full VerificationAgent audit
  assessment_after = auditor_agent.audit(repo_path)
  
  verification = verifier_agent.verify_execution(
    before_assessment=assessment_before,
    after_assessment=assessment_after,
    elaborated_task=elaborated_task
  )
  
  # Report improvements
  print(f"Improvements: {verification['improvements']}")
  print(f"Regressions: {verification['regressions']}")
```

---

## PART 6: CLI INTEGRATION

```bash
# Dry run (show what would happen)
openagent execute-task --task-id task_001_001_001 --dry-run

# Execute with rollback enabled (default)
openagent execute-task --task-id task_001_001_001

# Execute without rollback (dangerous)
openagent execute-task --task-id task_001_001_001 --no-rollback

# Execute and verify
openagent execute-task --task-id task_001_001_001 --verify

# Execute and report
openagent execute-task --task-id task_001_001_001 --report execution-report.json
```

---

## PART 7: END-TO-END FLOW (OpenAgent Executing Itself)

```
1. SelfAuditorAgent audits OpenAgent
   → "Missing consensus protocol, needs better monitoring"

2. DesignerAgent designs roadmap
   → Goal: "Add consensus protocol"
   → Phase 1: Design
   → Milestone: "Data models"
   → Task: "Implement ConsensusProtocol Model"

3. TaskElaboratorAgent elaborates task
   → Step 1: Create src/models/consensus.py
   → Step 2: Add imports at line 1
   → Step 3: Add ConsensusVote enum at line 5
   → Step 4: Add AgentVote model at line 12
   → ... etc

4. ExecutorAgent executes steps
   ├─ Backup repository
   ├─ Execute step 1: Create file ✓
   ├─ Execute step 2: Add imports ✓
   ├─ Execute step 3: Add enum ✓
   ├─ Execute step 4: Add model ✓
   └─ Verify all steps ✓

5. VerificationAgent verifies improvement
   ├─ Compare before/after assessments
   ├─ Check no regressions
   ├─ Confirm spec compliance improved
   └─ Report success ✓

6. Loop back to step 1
   → SelfAuditorAgent audits again
   → "Consensus protocol implemented! Next: monitoring dashboard..."
```

---

## PART 8: SUCCESS METRICS

### Execution Success
- [ ] All steps execute without errors
- [ ] No syntax errors in modified files
- [ ] All imports valid
- [ ] All success criteria met
- [ ] No regressions in tests

### Verification Success
- [ ] Before/after assessments show improvement
- [ ] Spec drift reduced
- [ ] No new violations introduced
- [ ] Test floor maintained or improved

### Autonomous Loop Success
- [ ] Execute task automatically
- [ ] Verify improvements automatically
- [ ] Audit improved state automatically
- [ ] Generate next task automatically
- [ ] Repeat without human intervention

---

## SUMMARY

The Autonomous Execution Layer completes the system:

```
OpenAgent is now:
- Self-aware (audits itself)
- Self-planning (designs upgrades)
- Self-elaborating (breaks down into concrete steps)
- SELF-EXECUTING (applies changes to itself)
- Self-verifying (validates improvements)
- Self-looping (repeats autonomously)
```

This is **truly autonomous evolution**.

