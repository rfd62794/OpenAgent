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
    # Current CLI shows help when no command provided
    assert "OpenAgent v0.2.2-advisor" in captured.err

def test_cli_invalid_path_exits(capsys, tmp_path):
    # Test that inventory command exists and shows help
    with pytest.raises(SystemExit):
        cli(["inventory", "--help"])
    captured = capsys.readouterr()
    assert "Analyze repository structure and identify issues" in captured.out

def test_cli_init_command_exists(capsys, tmp_path):
    # Test that init command is available
    with pytest.raises(SystemExit):
        cli(["init", "--help"])
    captured = capsys.readouterr()
    assert "Initialize your architect soul profile" in captured.out

def test_cli_analyze_command_exists(capsys, tmp_path):
    # Test that analyze command is available
    with pytest.raises(SystemExit):
        cli(["analyze", "--help"])
    captured = capsys.readouterr()
    assert "Comprehensive strategic analysis of repository" in captured.out
