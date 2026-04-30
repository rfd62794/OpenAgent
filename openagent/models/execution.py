"""
Pydantic models for the autonomous execution layer.

Enables tracking of task execution, step results, and rollback state.
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime, timezone


class StepResult(BaseModel):
    """Result of executing a single step"""
    step_id: str
    status: str  # "pending" | "success" | "failed" | "skipped"
    
    # Execution details
    action: str
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    
    # Results
    output: str = ""  # What happened
    error: Optional[str] = None  # If failed
    
    # Validation
    success_criteria_met: bool = False
    validation_errors: List[str] = Field(default_factory=list)
    
    # Timing
    duration_seconds: float = 0.0
    
    # Rollback info
    rollback_required: bool = False
    rollback_action: Optional[str] = None


class ExecutionContext(BaseModel):
    """Context for a single execution"""
    task_id: str
    repository_path: str
    
    # State tracking
    step_results: Dict[str, StepResult] = Field(default_factory=dict)
    overall_status: str = "pending"  # "pending" | "running" | "success" | "failed" | "rolled_back"
    
    # Backup info
    backup_commit: Optional[str] = None  # Git commit hash before execution
    backup_branch: Optional[str] = None  # Git branch name for backup
    
    # Timing
    start_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    end_time: Optional[datetime] = None
    
    # Safety
    dry_run: bool = False
    allow_rollback: bool = True


class ExecutionReport(BaseModel):
    """Final report of task execution"""
    task_id: str
    overall_status: str
    
    # Summary
    total_steps: int
    steps_executed: int
    steps_succeeded: int
    steps_failed: int
    
    # Changes
    files_created: List[str] = Field(default_factory=list)
    files_modified: List[str] = Field(default_factory=list)
    lines_added: int = 0
    lines_removed: int = 0
    
    # Verification
    imports_valid: bool = False
    tests_passed: bool = False
    no_syntax_errors: bool = False
    
    # Timeline
    start_time: datetime
    end_time: datetime
    total_duration_seconds: float
    
    # Details
    step_results: List[StepResult] = Field(default_factory=list)
    
    # Rollback info
    rolled_back: bool = False
    rollback_reason: Optional[str] = None
