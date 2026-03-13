import pytest
import os
from pathlib import Path
from unittest.mock import MagicMock, patch
from openagent.src.orchestration.orchestrator import MainOrchestrator, get_orchestrator
from openagent.src.orchestration.agent_factory import AgentFactory


@pytest.fixture(autouse=True)
def mock_env():
    """Mock environment variables."""
    with patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"}):
        yield


@pytest.fixture
def mock_agents():
    """Mock agents for testing components without LLM calls."""
    with patch("openagent.src.orchestration.orchestrator.get_agents") as mock_get:
        mock_auditor = MagicMock()
        mock_coder = MagicMock()
        mock_self_auditor = MagicMock()
        
        agents = {
            "auditor": mock_auditor,
            "coder": mock_coder,
            "self_auditor": mock_self_auditor
        }
        mock_get.return_value = agents
        yield agents


def test_orchestrator_initialization(mock_agents):
    """Test that orchestrator initializes correctly."""
    orchestrator = MainOrchestrator(verbose=False)
    
    assert orchestrator.auditor is not None
    assert orchestrator.coder is not None
    assert orchestrator.self_auditor is not None


def test_get_orchestrator_singleton():
    """Test that get_orchestrator returns singleton."""
    # Reset singleton for clean test
    import openagent.src.orchestration.orchestrator as orch_mod
    orch_mod._orchestrator = None
    
    orch1 = get_orchestrator(verbose=False)
    orch2 = get_orchestrator(verbose=False)
    
    assert orch1 is orch2


def test_agent_factory_creates_all_agents():
    """Test that AgentFactory creates all agents."""
    agents = AgentFactory.create_all_agents()
    
    assert "auditor" in agents
    assert "coder" in agents
    assert "self_auditor" in agents


def test_orchestrator_audit_repository(mock_agents):
    """Test that orchestrator can audit a repository."""
    repo_path = Path(__file__).parent.parent.parent
    orchestrator = MainOrchestrator(verbose=False)
    
    mock_result = MagicMock()
    mock_result.assessment_id = "test_id"
    mock_result.overall_status = "pass"
    mock_result.is_spec_compliant = True
    mock_result.is_constitutional = True
    
    orchestrator.auditor.audit.return_value = mock_result
    
    result = orchestrator.audit_repository(str(repo_path))
    
    assert result == mock_result
    orchestrator.auditor.audit.assert_called_once_with(str(repo_path))


def test_orchestrator_self_governance_workflow(mock_agents):
    """Test self-governance workflow."""
    orchestrator = MainOrchestrator(verbose=False)
    
    mock_result = MagicMock()
    mock_result.framework_health = "Excellent"
    mock_result.readiness_for_v03 = "High"
    mock_result.v03_recommended_features = ["Feature A"]
    mock_result.self_audit_id = "self_test"
    
    orchestrator.self_auditor.audit_framework.return_value = mock_result
    
    result = orchestrator.self_governance_workflow()
    
    assert result["success"]
    assert result["self_audit_result"] == mock_result
