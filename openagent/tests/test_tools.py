"""Tests for ADK tools."""

import pytest
from pathlib import Path
from openagent.src.tools.repo_scanner_tool import scan_repository, scan_specific_directory
from openagent.src.tools.doc_reader_tool import read_document, parse_spec_md
from openagent.src.tools.state_writer_tool import update_current_state


def test_scan_repository():
    """Test repository scanning."""
    # Path to OpenAgent root
    repo_path = Path(__file__).parent.parent.parent
    
    result = scan_repository(str(repo_path))
    
    assert result["success"]
    assert "total_files" in result
    assert "total_dirs" in result
    assert "file_counts" in result
    assert "key_files" in result


def test_scan_specific_directory():
    """Test scanning a specific directory."""
    repo_path = Path(__file__).parent.parent.parent
    
    result = scan_specific_directory(str(repo_path), "openagent/src")
    
    assert result["success"]
    assert "files" in result
    assert result["file_count"] >= 0


def test_read_document():
    """Test reading a document."""
    repo_path = Path(__file__).parent.parent.parent
    
    # Try to read README.md
    result = read_document(str(repo_path), "README.md")
    
    if result["exists"]:
        assert result["success"]
        assert "content" in result
        assert len(result["content"]) > 0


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
