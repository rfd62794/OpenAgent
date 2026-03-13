"""Tests for SelfAuditorAgent."""

import os
import pytest
from pathlib import Path
from openagent.src.agents.self_auditor_agent import SelfAuditorAgent
from openagent.src.models.self_audit_finding import SelfAuditResult


def test_self_auditor_agent_initialization(monkeypatch):
    """Test that SelfAuditorAgent initializes correctly."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    self_auditor = SelfAuditorAgent()
    assert self_auditor.name == "self_auditor"
    assert "audit" in self_auditor.description.lower()
    assert self_auditor.llm is not None


def test_self_auditor_agent_uses_gemini(monkeypatch):
    """Test that SelfAuditorAgent defaults to Gemini model."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    self_auditor = SelfAuditorAgent()
    assert "gemini" in self_auditor.model.lower()


def test_self_auditor_identifies_framework_structure(monkeypatch):
    """Test that SelfAuditorAgent can analyze framework structure."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    self_auditor = SelfAuditorAgent()
    
    # Path to openagent root (C:\Github\OpenAgent)
    # __file__ is openagent/tests/test_self_auditor_agent.py
    # .parent is openagent/tests/
    # .parent.parent is openagent/
    # .parent.parent.parent is OpenAgent/ (root)
    repo_path = Path(__file__).parent.parent.parent
    structure = self_auditor._analyze_framework_structure(repo_path)
    
    # Should identify agents
    assert "agents" in structure
    assert isinstance(structure["agents"], list)
    assert len(structure["agents"]) >= 2  # auditor, coder
    
    # Should count tests
    assert "tests" in structure
    assert isinstance(structure["tests"], int)
    assert structure["tests"] >= 2


def test_self_auditor_audit_framework_structure_only(monkeypatch):
    """Test the structure analysis part of audit_framework without LLM call."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    
    if os.getenv("OPENROUTER_API_KEY") == "sk-or-test-key":
        pytest.skip("Skipping real LLM call in unit test")

    self_auditor = SelfAuditorAgent()
    repo_path = Path(__file__).parent.parent.parent.parent
    result = self_auditor.audit_framework(str(repo_path))
    
    assert isinstance(result, SelfAuditResult)
    assert result.self_audit_id is not None
