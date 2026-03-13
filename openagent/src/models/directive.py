"""
Directive data model for CoderAgent output.

A Directive is an atomic, executable specification for code changes.
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class CodeChange(BaseModel):
    """A single code change within a directive."""
    
    file_path: str = Field(
        ...,
        description="Relative path to the file to modify"
    )
    operation: str = Field(
        ...,
        description="'create', 'modify', 'delete', or 'refactor'"
    )
    description: str = Field(
        ...,
        description="What change to make and why"
    )
    code_snippet: Optional[str] = Field(
        None,
        description="Code to add/modify (if applicable)"
    )
    dependencies: List[str] = Field(
        default_factory=list,
        description="Other files this change depends on"
    )


class TestRequirement(BaseModel):
    """A test requirement for this directive."""
    
    test_type: str = Field(
        ...,
        description="'unit', 'integration', or 'e2e'"
    )
    test_description: str = Field(
        ...,
        description="What the test should verify"
    )
    success_criteria: str = Field(
        ...,
        description="How to know the test passes"
    )


class Directive(BaseModel):
    """Complete directive from CoderAgent."""
    
    # Metadata
    directive_id: str = Field(
        ...,
        description="Unique ID for this directive (timestamp-based)"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the directive was generated"
    )
    parent_assessment_id: str = Field(
        ...,
        description="ID of the AuditorAgent assessment that triggered this"
    )
    
    # Directive Content
    title: str = Field(
        ...,
        description="Short title summarizing the directive"
    )
    description: str = Field(
        ...,
        description="Detailed explanation of what this directive accomplishes"
    )
    spec_requirement: str = Field(
        ...,
        description="Which SPEC.md requirement(s) this addresses"
    )
    
    # Implementation
    code_changes: List[CodeChange] = Field(
        default_factory=list,
        description="All code changes required"
    )
    execution_order: List[str] = Field(
        default_factory=list,
        description="Order to apply changes (file paths)"
    )
    
    # Testing
    test_requirements: List[TestRequirement] = Field(
        default_factory=list,
        description="Tests required to verify the directive"
    )
    test_floor_requirement: dict = Field(
        default_factory=dict,
        description="Required test results (e.g., {'passed': 68, 'skipped': 0, 'failed': 0})"
    )
    
    # Metadata
    atomicity: str = Field(
        default="atomic",
        description="'atomic' (single commit) or 'phased' (multiple commits)"
    )
    blocking_on: List[str] = Field(
        default_factory=list,
        description="Other directives this depends on"
    )
    estimated_effort: str = Field(
        default="medium",
        description="'quick' (<30min), 'medium' (30min-2hr), 'large' (2hr+)"
    )
    
    # Status
    is_executable: bool = Field(
        default=True,
        description="Whether this directive can be executed immediately"
    )
    requires_human_review: bool = Field(
        default=False,
        description="Whether human review is required before execution"
    )
    
    model_config = {
        "json_encoders": {
            datetime: lambda v: v.isoformat()
        }
    }


# Factory function for easy creation
def create_directive(
    directive_id: str,
    parent_assessment_id: str,
    title: str,
    description: str,
    spec_requirement: str,
    code_changes: Optional[List[CodeChange]] = None,
    test_requirements: Optional[List[TestRequirement]] = None,
    execution_order: Optional[List[str]] = None,
    atomicity: str = "atomic",
    estimated_effort: str = "medium",
) -> Directive:
    """
    Factory function to create a Directive.
    """
    return Directive(
        directive_id=directive_id,
        parent_assessment_id=parent_assessment_id,
        title=title,
        description=description,
        spec_requirement=spec_requirement,
        code_changes=code_changes or [],
        test_requirements=test_requirements or [],
        execution_order=execution_order or [],
        atomicity=atomicity,
        estimated_effort=estimated_effort,
    )
