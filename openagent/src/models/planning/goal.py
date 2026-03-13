from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class Goal(BaseModel):
    """Specific high-level strategic objective."""
    goal_id: str = Field(..., description="Unique identifier for the goal")
    title: str = Field(..., description="Goal title")
    description: str = Field(..., description="Detailed description")
    
    status: str = Field("planned", description="Current status (planned/in_progress/complete/blocked)")
    priority: str = Field("medium", description="Priority level (critical/high/medium/low)")
    
    success_criteria: List[str] = Field(default_factory=list, description="Measurable outcomes for completion")
    related_phases: List[str] = Field(default_factory=list, description="IDs of phases belonging to this goal")
    
    owner: Optional[str] = None
    timeline: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
