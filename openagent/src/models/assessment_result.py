"""
Assessment result data model for AuditorAgent.

Represents the outcome of auditing a repository against its SPEC.md.
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class SpecDriftFinding(BaseModel):
    """A single spec drift violation."""
    
    severity: str = Field(
        ...,
        description="'critical', 'warning', or 'info'"
    )
    finding: str = Field(
        ...,
        description="Description of the drift or violation"
    )
    location: Optional[str] = Field(
        None,
        description="File path or code location (e.g., 'src/foo.py:42')"
    )
    recommendation: str = Field(
        ...,
        description="How to fix this violation"
    )


class ConstitutionalViolation(BaseModel):
    """A violation of the repository's CONSTITUTION.md."""
    
    principle: str = Field(
        ...,
        description="Which constitutional principle was violated (e.g., 'SOLID', 'KISS', 'Test Floor')"
    )
    violation: str = Field(
        ...,
        description="Specific violation description"
    )
    evidence: str = Field(
        ...,
        description="Code or evidence of the violation"
    )
    severity: str = Field(
        default="warning",
        description="'critical' or 'warning'"
    )


class AssessmentResult(BaseModel):
    """Complete assessment result from AuditorAgent."""
    
    # Metadata
    assessment_id: str = Field(
        ...,
        description="Unique ID for this assessment (timestamp-based)"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the assessment was performed"
    )
    repository_path: str = Field(
        ...,
        description="Path to the repository being audited"
    )
    
    # Overall Status
    is_spec_compliant: bool = Field(
        ...,
        description="Whether the repository is fully compliant with SPEC.md"
    )
    is_constitutional: bool = Field(
        ...,
        description="Whether the repository adheres to CONSTITUTION.md"
    )
    overall_status: str = Field(
        ...,
        description="'pass', 'warning', or 'fail'"
    )
    
    # Findings
    spec_drift_findings: List[SpecDriftFinding] = Field(
        default_factory=list,
        description="All spec drift violations detected"
    )
    constitutional_violations: List[ConstitutionalViolation] = Field(
        default_factory=list,
        description="All constitutional principle violations"
    )
    
    # Metrics
    test_floor_status: dict = Field(
        default_factory=dict,
        description="Test pass/skip/fail counts (e.g., {'passed': 68, 'skipped': 0, 'failed': 0})"
    )
    code_coverage: Optional[float] = Field(
        None,
        description="Code coverage percentage (0-100)"
    )
    
    # Recommendations
    summary: str = Field(
        ...,
        description="Executive summary of the assessment"
    )
    next_steps: List[str] = Field(
        default_factory=list,
        description="Recommended actions (in priority order)"
    )
    
    # Metadata for SelfAuditorAgent
    requires_human_review: bool = Field(
        default=False,
        description="Whether this assessment requires human review"
    )
    blocking_issues: List[str] = Field(
        default_factory=list,
        description="Issues that block implementation"
    )
    
    class Config:
        """Pydantic config for JSON serialization."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Factory function for easy creation
def create_assessment_result(
    assessment_id: str,
    repository_path: str,
    is_spec_compliant: bool,
    is_constitutional: bool,
    summary: str,
    spec_drift_findings: Optional[List[SpecDriftFinding]] = None,
    constitutional_violations: Optional[List[ConstitutionalViolation]] = None,
    test_floor_status: Optional[dict] = None,
    next_steps: Optional[List[str]] = None,
) -> AssessmentResult:
    """
    Factory function to create an AssessmentResult.
    """
    # Determine overall status
    if not is_spec_compliant or not is_constitutional:
        overall_status = "fail"
    elif spec_drift_findings or constitutional_violations:
        overall_status = "warning"
    else:
        overall_status = "pass"
    
    return AssessmentResult(
        assessment_id=assessment_id,
        repository_path=repository_path,
        is_spec_compliant=is_spec_compliant,
        is_constitutional=is_constitutional,
        overall_status=overall_status,
        summary=summary,
        spec_drift_findings=spec_drift_findings or [],
        constitutional_violations=constitutional_violations or [],
        test_floor_status=test_floor_status or {},
        next_steps=next_steps or [],
    )
