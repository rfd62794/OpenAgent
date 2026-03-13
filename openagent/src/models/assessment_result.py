from pydantic import BaseModel, Field
from typing import List

class TestFloor(BaseModel):
    passing: int = Field(..., description="Number of passing tests")
    failing: int = Field(..., description="Number of failing tests")
    skipped: int = Field(..., description="Number of skipped tests")
    ok: bool = Field(..., description="True if failing and skipped are both 0")

class AssessmentResult(BaseModel):
    repo_name: str = Field(..., description="Name of the repository")
    phase_current: str = Field(..., description="Current development phase")
    what_is_built: str = Field(..., description="Description of built components (2-3 sentences max)")
    what_is_stubbed: List[str] = Field(default_factory=list, description="List of stubbed modules or files")
    test_floor: TestFloor = Field(..., description="Current test coverage metrics")
    open_questions: List[str] = Field(default_factory=list, description="Unresolved architectural or implementation questions")
    recent_decisions: List[str] = Field(default_factory=list, description="Recently adopted ADRs or critical decisions")
    files_in_scope: List[str] = Field(default_factory=list, description="Filenames relevant to the current directive scope")
    complexity_flags: List[str] = Field(default_factory=list, description="Warning flags for high cyclomatic complexity or tech debt")
    doc_gaps: List[str] = Field(default_factory=list, description="Missing or outdated documentation items")
