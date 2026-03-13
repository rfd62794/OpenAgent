"""Tests for AuditorAgent."""

import pytest
from pathlib import Path
from openagent.src.agents.auditor_agent import AuditorAgent
from openagent.src.models.assessment_result import AssessmentResult


def test_auditor_agent_initialization(monkeypatch):
    """Test that AuditorAgent initializes correctly."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    auditor = AuditorAgent()
    assert auditor.name == "auditor"
    assert "audit" in auditor.description.lower()
    assert auditor.llm is not None


def test_auditor_agent_audit_missing_repo(tmp_path, monkeypatch):
    """Test that auditor raises error for missing repository."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    auditor = AuditorAgent()
    
    with pytest.raises(ValueError, match="Repository not found"):
        auditor.audit(str(tmp_path / "nonexistent"))


def test_auditor_agent_audit_creates_assessment_result():
    """Test that audit returns an AssessmentResult."""
    # This test might skip if no API key is set, but structurally we test it.
    import os
    if not os.getenv("OPENROUTER_API_KEY"):
        pytest.skip("OPENROUTER_API_KEY not set")

    auditor = AuditorAgent()
    
    # Test with OpenAgent's own repository
    repo_path = Path(__file__).parent.parent.parent  # Root of openagent
    
    result = auditor.audit(str(repo_path))
    
    # Validate result structure
    assert isinstance(result, AssessmentResult)
    assert result.assessment_id is not None
    assert result.repository_path == str(repo_path)
    assert isinstance(result.is_spec_compliant, bool)
    assert isinstance(result.is_constitutional, bool)
    assert result.overall_status in ["pass", "warning", "fail"]
    assert isinstance(result.summary, str)
    assert isinstance(result.next_steps, list)
