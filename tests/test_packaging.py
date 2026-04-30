"""Tests for PyPI packaging and installation."""

import subprocess
import tempfile
import sys
from pathlib import Path
import pytest


def test_build_creates_artifacts():
    """Test that uv build creates wheel and sdist."""
    # Run build command with uv
    result = subprocess.run(
        ["uv", "build"],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent
    )
    
    assert result.returncode == 0, f"Build failed: {result.stderr}"
    
    # Check that artifacts were created
    dist_dir = Path(__file__).parent.parent / "dist"
    wheel_files = list(dist_dir.glob("*.whl"))
    sdist_files = list(dist_dir.glob("*.tar.gz"))
    
    assert len(wheel_files) > 0, "No wheel files created"
    assert len(sdist_files) > 0, "No sdist files created"
    
    # Check file names
    assert any("openagent" in f.name for f in wheel_files)
    assert any("openagent" in f.name for f in sdist_files)


def test_twine_check_passes():
    """Test that twine check passes on all artifacts."""
    dist_dir = Path(__file__).parent.parent / "dist"
    
    # Only check actual package files (wheel and sdist)
    artifacts = list(dist_dir.glob("*.whl")) + list(dist_dir.glob("*.tar.gz"))
    for artifact in artifacts:
        result = subprocess.run(
            ["uv", "run", "twine", "check", str(artifact)],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0, f"Twine check failed for {artifact}: {result.stderr}"
        assert "PASSED" in result.stdout, f"Twine check output unexpected for {artifact}"


def test_cli_works_after_installation():
    """Test that CLI commands work after installation."""
    # Test basic CLI functionality
    result = subprocess.run(
        ["uv", "run", "openagent", "--help"],
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 0, f"CLI help failed: {result.stderr}"
    assert "OpenAgent" in result.stdout, "CLI help output missing OpenAgent"


def test_init_command_available():
    """Test that init command is available."""
    result = subprocess.run(
        ["uv", "run", "openagent", "init", "--help"],
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 0, f"Init help failed: {result.stderr}"
    assert "Initialize your architect soul profile" in result.stdout
