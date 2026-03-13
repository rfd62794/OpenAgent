from typing import List, Optional, Dict
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime, date, timezone

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class PhaseTimeline(BaseModel):
    estimated_days: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None

class Phase(BaseModel):
    """Logical grouping of work that can be validated at gates."""
    phase_id: str = Field(..., description="Unique phase ID")
    phase_number: int = Field(..., description="Phase sequence number")
    title: str = Field(..., description="Phase title")
    description: str = Field(..., description="Phase description")
    
    goal_id: str = Field(..., description="ID of the parent goal")
    
    status: str = Field("planned", description="planned/in_progress/blocked/complete")
    priority: int = Field(1, description="Execution order")
    
    timeline: PhaseTimeline
    milestones: List[str] = Field(default_factory=list, description="IDs of milestones in this phase")
    
    entry_criteria: List[str] = Field(default_factory=list)
    exit_criteria: List[str] = Field(default_factory=list)
    
    dependencies: List[str] = Field(default_factory=list, description="IDs of phases that must complete first")
    risk_level: RiskLevel = RiskLevel.MEDIUM
    risks: List[str] = Field(default_factory=list)
    mitigation: List[str] = Field(default_factory=list)
