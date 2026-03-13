"""
Models for autonomous evolution cycles.

Tracks state and results across multiple evolution iterations.
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class CycleResult(BaseModel):
    """Result of a single evolution cycle"""
    
    cycle_number: int
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Phases
    audit_result: dict = Field(default_factory=dict)  # Serialized AssessmentResult
    plan_result: dict = Field(default_factory=dict)  # Serialized Roadmap
    elaboration_results: List[dict] = Field(default_factory=list)  # Serialized ElaboratedTasks
    execution_result: dict = Field(default_factory=dict)  # Serialized ExecutionReport
    verification_result: dict = Field(default_factory=dict)  # Serialized VerificationReport
    
    # Summary
    task_executed: str = "" # Title of task executed
    framework_health_before: str = ""
    framework_health_after: str = ""
    improvements_detected: List[str] = Field(default_factory=list)
    regressions_detected: List[str] = Field(default_factory=list)
    
    # Status
    overall_status: str = "pending" # "success" | "failed" | "rolled_back"
    blockers: List[str] = Field(default_factory=list)
    
    # Next step
    next_priority: Optional[str] = None
    
    # Timing
    duration_seconds: float = 0.0
    
    # Artifacts
    roadmap_file: Optional[str] = None
    executable_roadmap_file: Optional[str] = None
    execution_report_file: Optional[str] = None


class EvolutionSummary(BaseModel):
    """Summary of multiple evolution cycles"""
    
    total_cycles: int
    cycles_completed: int
    cycles_successful: int
    cycles_failed: int
    
    # Cumulative changes
    total_files_created: int = 0
    total_files_modified: int = 0
    total_lines_added: int = 0
    total_lines_removed: int = 0
    
    # Health trajectory
    health_start: str = ""
    health_end: str = ""
    health_improved: bool = False
    
    # Improvements
    all_improvements: List[str] = Field(default_factory=list)
    all_blockers: List[str] = Field(default_factory=list)
    
    # Cycle details
    cycle_results: List[CycleResult] = Field(default_factory=list)
    
    # Timeline
    start_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    end_time: Optional[datetime] = None
    total_duration_seconds: float = 0.0
    
    # Final state
    final_framework_state: dict = Field(default_factory=dict)
