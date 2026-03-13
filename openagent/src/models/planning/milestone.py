from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field

class ValidationMethod(str, Enum):
    CODE_REVIEW = "code_review"
    TEST_SUITE = "test_suite"
    INTEGRATION_TEST = "integration_test"
    MANUAL_VERIFICATION = "manual_verification"

class EffortEstimate(BaseModel):
    best_case_hours: float
    likely_hours: float
    worst_case_hours: float

class Milestone(BaseModel):
    """Specific deliverable that validates phase progress."""
    milestone_id: str = Field(..., description="Unique milestone ID")
    title: str = Field(..., description="Milestone title")
    description: str = Field(..., description="Milestone details")
    
    phase_id: str = Field(..., description="Parent phase ID")
    sequence: int = Field(..., description="Order within phase")
    
    status: str = Field("pending", description="pending/in_progress/completed/blocked")
    
    deliverables: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str] = Field(default_factory=list)
    
    effort_estimate: EffortEstimate
    dependencies: List[str] = Field(default_factory=list, description="IDs of milestones that must complete first")
    
    validation_method: ValidationMethod = ValidationMethod.TEST_SUITE
    validator: str = "agent"  # human_or_agent
    
    risks: List[str] = Field(default_factory=list)
