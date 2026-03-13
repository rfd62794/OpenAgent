"""Tests for full loop orchestrator"""

import pytest
import os
from pathlib import Path
from dotenv import load_dotenv
from openagent.src.orchestration.full_loop_orchestrator import FullLoopOrchestrator
from openagent.src.models.evolution_cycle import CycleResult, EvolutionSummary

# Load environment variables
load_dotenv()

def test_full_loop_orchestrator_initialization():
    """Test orchestrator initializes correctly"""
    # Requires OPENROUTER_API_KEY for Agent initialization
    orchestrator = FullLoopOrchestrator(verbose=False)
    
    assert orchestrator.self_auditor is not None
    assert orchestrator.elaborator is not None
    assert orchestrator.executor is not None
    assert orchestrator.verifier is not None


@pytest.mark.skipif(not os.getenv("OPENROUTER_API_KEY"), reason="OPENROUTER_API_KEY not set")
def test_evolve_one_cycle():
    """Test a single evolution cycle"""
    orchestrator = FullLoopOrchestrator(verbose=True)
    repo_path = str(Path(__file__).parent.parent.parent)
    
    # We use a dry run for the executor if we want to avoid actual changes,
    # but the FullLoopOrchestrator currently has dry_run=False hardcoded in evolve_one_cycle Phase 4.
    # To test safely, we should potentially mock the executor or use a temp repo.
    # However, for this specific test, we'll assume the environment is safe or the user wants to see it run.
    # Given the complexity, let's at least check if it initializes and can run audit.
    
    # Actually, let's mock the audit to return no recommendations so it finishes early and safely.
    from unittest.mock import MagicMock
    orchestrator.self_auditor.audit_framework = MagicMock()
    mock_assessment = MagicMock()
    mock_assessment.framework_health = "Healthy"
    mock_assessment.v03_recommended_features = []
    mock_assessment.dict.return_value = {"health": "Healthy"}
    orchestrator.self_auditor.audit_framework.return_value = mock_assessment
    
    cycle_result = orchestrator.evolve_one_cycle(repo_path, 1)
    
    assert isinstance(cycle_result, CycleResult)
    assert cycle_result.cycle_number == 1
    assert cycle_result.overall_status == "success"
    assert cycle_result.framework_health_before == "Healthy"


@pytest.mark.skipif(not os.getenv("OPENROUTER_API_KEY"), reason="OPENROUTER_API_KEY not set")
def test_evolve_autonomous():
    """Test multi-cycle autonomous evolution with mocks"""
    orchestrator = FullLoopOrchestrator(verbose=False)
    repo_path = str(Path(__file__).parent.parent.parent)
    
    from unittest.mock import MagicMock
    orchestrator.self_auditor.audit_framework = MagicMock()
    mock_assessment = MagicMock()
    mock_assessment.framework_health = "Healthy"
    mock_assessment.v03_recommended_features = []
    mock_assessment.dict.return_value = {"health": "Healthy"}
    orchestrator.self_auditor.audit_framework.return_value = mock_assessment
    
    summary = orchestrator.evolve_autonomous(
        repository_path=repo_path,
        max_cycles=2,
    )
    
    assert isinstance(summary, EvolutionSummary)
    assert summary.cycles_completed == 1 # Ends early because no recommendations
    assert summary.health_start == "Healthy"
