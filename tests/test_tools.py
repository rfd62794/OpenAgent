"""Tests for ADK tools."""

import pytest
from pathlib import Path
from openagent.tools.repo_scanner_tool import scan_repository, scan_specific_directory
from openagent.tools.doc_reader_tool import read_document, parse_spec_md
from openagent.tools.state_writer_tool import update_current_state


def test_scan_repository():
    """Test repository scanning."""
    # Use a controlled test directory instead of full repo
    repo_path = Path(__file__).parent / "test_repo_data"
    repo_path.mkdir(exist_ok=True)
    
    # Create some test files
    (repo_path / "test.py").write_text("print('hello')")
    (repo_path / "README.md").write_text("# Test")
    (repo_path / "subdir").mkdir(exist_ok=True)
    (repo_path / "subdir" / "nested.py").write_text("x = 1")
    
    result = scan_repository(str(repo_path))
    
    assert result["success"]
    assert "total_files" in result
    assert "total_dirs" in result
    assert "file_counts" in result
    assert result["total_files"] >= 3  # At least our test files
    assert "key_files" in result


def test_scan_specific_directory():
    """Test scanning a specific directory."""
    # Use the same test directory we created above
    repo_path = Path(__file__).parent / "test_repo_data"
    
    result = scan_specific_directory(str(repo_path), "subdir")
    
    assert result["success"]
    assert "files" in result
    assert result["file_count"] >= 1  # At least nested.py


def test_read_document():
    """Test reading a document."""
    # Use our test directory with the README we created
    repo_path = Path(__file__).parent / "test_repo_data"
    
    # Try to read README.md
    result = read_document(str(repo_path), "README.md")
    
    assert result["success"]
    assert result["exists"]
    assert "content" in result
    assert "# Test" in result["content"]


def test_update_current_state(tmp_path):
    """Test updating state file in a temporary directory."""
    # Create required directory structure in tmp_path
    state_dir = tmp_path / "docs" / "state"
    state_dir.mkdir(parents=True)
    
    result = update_current_state(
        str(tmp_path),
        phase="Phase 1",
        status="Testing",
        notes="Tool wrapping test"
    )
    
    assert result["success"]
    assert "timestamp" in result
    
    state_file = state_dir / "current.md"
    assert state_file.exists()
    content = state_file.read_text(encoding="utf-8")
    assert "Phase 1" in content
    assert "Tool wrapping test" in content
