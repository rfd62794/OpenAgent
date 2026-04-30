import pytest
import os
import sys
from pathlib import Path

# Import CLI as a module to handle relative imports
from openagent.cli import cli
from click.testing import CliRunner

def test_cli_repo_path_required(capsys):
    with pytest.raises(SystemExit):
        cli([])
    captured = capsys.readouterr()
    assert "the following arguments are required: --repo" in captured.err

def test_cli_invalid_path_exits(capsys, tmp_path):
    invalid_path = str(tmp_path / "does_not_exist")
    result = cli(["--repo", invalid_path])
    assert result == 1
    captured = capsys.readouterr()
    assert "Error: Repository path does not exist" in captured.out

def test_cli_full_run_aborts_on_missing_contract(capsys, tmp_path):
    repo_dir = tmp_path / "repo"
    repo_dir.mkdir()
    from openagent.cli import run_flow
    with pytest.raises(SystemExit) as e:
        # Mocking check_api_key out to avoid env issues
        from unittest.mock import patch
        with patch('openagent.cli.check_api_key'):
             run_flow(str(repo_dir), "intent", False, None)
    assert e.value.code == 1
    out = capsys.readouterr().out
    assert "OpenAgent Bootstrap Report" in out

def test_cli_override_floor_empty_reason_exits(capsys, tmp_path):
    repo_dir = tmp_path / "repo"
    repo_dir.mkdir()
    
    with pytest.raises(SystemExit) as e:
        cli(["--repo", str(repo_dir), "--override-floor", ""])
        
    assert e.value.code == 1
    captured = capsys.readouterr()
    assert "--override-floor requires a non-empty reason string" in captured.out
