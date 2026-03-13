from typing import List, Optional, Dict
from enum import Enum
from pydantic import BaseModel, Field

class TaskType(str, Enum):
    CODE = "code"
    TEST = "test"
    DESIGN = "design"
    DOCS = "docs"
    REFACTOR = "refactor"
    REVIEW = "review"

class TaskEffortEstimate(BaseModel):
    best_case_minutes: int
    likely_minutes: int
    worst_case_minutes: int

class Task(BaseModel):
    """Atomic, completable unit of work."""
    task_id: str = Field(..., description="Unique task ID")
    title: str = Field(..., description="Task title")
    description: str = Field(..., description="Brief description")
    
    milestone_id: str = Field(..., description="Parent milestone ID")
    sequence: int = Field(..., description="Order within milestone")
    
    status: str = Field("pending", description="pending/in_progress/in_review/completed/blocked")
    task_type: TaskType = TaskType.CODE
    
    file_paths: List[str] = Field(default_factory=list)
    description_detailed: Optional[str] = None
    
    effort_estimate: TaskEffortEstimate
    dependencies: List[str] = Field(default_factory=list, description="IDs of tasks that must complete first")
    
    acceptance_criteria: List[str] = Field(default_factory=list)
    
    test_requirements: Dict[str, List[str]] = Field(
        default_factory=lambda: {"unit_tests": [], "integration_tests": []}
    )
    
    code_review_points: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
