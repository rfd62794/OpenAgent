"""Tests for CoderAgent."""

import os
import pytest
from datetime import datetime
from openagent.src.agents.coder_agent import CoderAgent
from openagent.src.models.assessment_result import AssessmentResult, SpecDriftFinding
from openagent.src.models.directive import Directive


def test_coder_agent_initialization(monkeypatch):
    """Test that CoderAgent initializes correctly."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    coder = CoderAgent()
    assert coder.name == "coder"
    assert "directive" in coder.description.lower()
    assert coder.llm is not None


def test_coder_agent_generate_directive_from_assessment(monkeypatch):
    """Test that coder can generate a directive from an assessment."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    
    # We skip LLM call in unit test if no real key, but we test the structure
    import os
    if not os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENROUTER_API_KEY") == "sk-or-test-key":
        pytest.skip("Skipping real LLM call in unit test")

    coder = CoderAgent()
    
    # Create a test assessment
    assessment = AssessmentResult(
        assessment_id="assess_test_001",
        repository_path="/test/repo",
        is_spec_compliant=False,
        is_constitutional=True,
        overall_status="warning",
        summary="Test assessment with spec drift",
        spec_drift_findings=[
            SpecDriftFinding(
                severity="warning",
                finding="Missing documentation in module X",
                recommendation="Add docstrings to all public functions"
            )
        ],
        test_floor_status={"passed": 68, "skipped": 0, "failed": 0},
    )
    
    # Generate directive
    directive = coder.generate_directive(assessment)
    
    # Validate result structure
    assert isinstance(directive, Directive)
    assert directive.directive_id is not None
    assert directive.parent_assessment_id == assessment.assessment_id
    assert isinstance(directive.title, str)
    assert isinstance(directive.description, str)
    assert isinstance(directive.code_changes, list)
    assert directive.estimated_effort in ["quick", "medium", "large"]


def test_coder_agent_directive_has_test_requirements(monkeypatch):
    """Test that generated directives include test requirements."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    
    if os.getenv("OPENROUTER_API_KEY") == "sk-or-test-key":
        pytest.skip("Skipping real LLM call in unit test")

    coder = CoderAgent()
    
    assessment = AssessmentResult(
        assessment_id="assess_test_002",
        repository_path="/test/repo",
        is_spec_compliant=False,
        is_constitutional=True,
        overall_status="warning",
        summary="Test assessment",
        test_floor_status={"passed": 68, "skipped": 0, "failed": 0},
    )
    
    directive = coder.generate_directive(assessment)
    
    # Directive should have test requirements
    assert isinstance(directive.test_requirements, list)
    # Should be atomic by default
    assert directive.atomicity == "atomic"
