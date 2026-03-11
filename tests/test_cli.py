import pytest
import os
from openagent.cli import main

def test_cli_repo_path_required(capsys):
    with pytest.raises(SystemExit):
        main([])
    captured = capsys.readouterr()
    assert "the following arguments are required: --repo" in captured.err

def test_cli_invalid_path_exits(capsys, tmp_path):
    invalid_path = str(tmp_path / "does_not_exist")
    result = main(["--repo", invalid_path])
    assert result == 1
    captured = capsys.readouterr()
    assert "Error: Repository path does not exist" in captured.out
