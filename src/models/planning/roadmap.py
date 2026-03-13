from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from datetime import datetime, timezone

from .goal import Goal
from .phase import Phase
from .milestone import Milestone
from .task import Task

class RoadmapSummary(BaseModel):
    """Summary metrics for the roadmap."""
    total_goals: int
    total_phases: int
    total_milestones: int
    total_tasks: int
    estimated_effort_days: float
    critical_path_days: float
    risk_level: str

class Roadmap(BaseModel):
    """Root container for a hierarchical development plan."""
    roadmap_id: str = Field(..., description="Unique roadmap ID")
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source_assessment: str = Field(..., description="ID of source assessment")
    
    goals: List[Goal] = Field(default_factory=list)
    phases: List[Phase] = Field(default_factory=list)
    milestones: List[Milestone] = Field(default_factory=list)
    tasks: List[Task] = Field(default_factory=list)
    
    # task_id -> [dependent_task_ids]
    dependencies: Dict[str, List[str]] = Field(default_factory=dict)
    
    summary: RoadmapSummary
    validation_errors: List[str] = Field(default_factory=list)
    is_executable: bool = True
