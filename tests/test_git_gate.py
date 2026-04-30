import pytest
from pathlib import Path
from openagent.legacy.git_gate import GitGate
from unittest.mock import patch, MagicMock

def test_git_gate_requires_confirmation_to_commit(tmp_path):
    gate = GitGate(tmp_path)
    
    # Mock has_changes to return True and diff summary to return something
    gate.has_changes = MagicMock(return_value=True)
    gate.get_diff_summary = MagicMock(return_value="Changes exist")
    
    # Passing confirm_fn=lambda: False means the architect selected "n"
    committed = gate.commit("Test commit", confirm_fn=lambda _: False)
    
    assert committed is False

def test_git_gate_requires_confirmation_to_push(tmp_path):
    gate = GitGate(tmp_path)
    
    # Passing confirm_fn=lambda: False means the architect selected "n"
    pushed = gate.push(confirm_fn=lambda _: False)
    
    assert pushed is False
