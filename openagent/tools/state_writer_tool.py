"""
StateWriter Tool: Update and write state files.

Wrapped from v0.1 state_writer.py for ADK compatibility.
Uses Automatic Function Wrapping (ADK v1.27.0+).
"""

from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import json


def update_current_state(
    repository_path: str,
    phase: str,
    status: str,
    notes: Optional[str] = None,
    metrics: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Update the current.md state file with progress.
    
    Args:
        repository_path: Path to the repository root.
        phase: Current phase (e.g., "Phase 1", "Phase 2").
        status: Status update (e.g., "In Progress", "Complete").
        notes: Optional notes about the current state.
        metrics: Optional metrics dict (e.g., test results).
    
    Returns:
        A dictionary indicating success or error of the state update.
    """
    repo_path = Path(repository_path)
    state_file = repo_path / "docs" / "state" / "current.md"
    
    # Ensure directory exists
    state_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Read existing state
    existing_content = ""
    if state_file.exists():
        existing_content = state_file.read_text(encoding="utf-8")
    
    # Build update
    timestamp = datetime.utcnow().isoformat()
    update = f"\n## {timestamp}\n\n**Phase**: {phase}\n**Status**: {status}\n"
    
    if notes:
        update += f"\n**Notes**: {notes}\n"
    
    if metrics:
        update += "\n**Metrics**:\n"
        for key, value in metrics.items():
            update += f"- {key}: {value}\n"
    
    # Append to file
    new_content = existing_content + update
    
    try:
        state_file.write_text(new_content, encoding="utf-8")
        return {
            "success": True,
            "message": f"Updated {state_file}",
            "timestamp": timestamp,
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to write state file: {str(e)}",
        }


def write_assessment_result(
    repository_path: str,
    assessment_id: str,
    assessment_data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Write an assessment result to a timestamped JSON file.
    
    Args:
        repository_path: Path to the repository root.
        assessment_id: ID of the assessment.
        assessment_data: Assessment result data dictionary.
    
    Returns:
        A dictionary indicating success, the path to the assessment file, and assessment ID.
    """
    repo_path = Path(repository_path)
    assessments_dir = repo_path / "docs" / "assessments"
    assessments_dir.mkdir(parents=True, exist_ok=True)
    
    # Write assessment to file
    assessment_file = assessments_dir / f"{assessment_id}.json"
    
    try:
        # Handle datetime in assessment_data if necessary or rely on default=str
        assessment_file.write_text(json.dumps(assessment_data, indent=2, default=str), encoding="utf-8")
        return {
            "success": True,
            "message": f"Wrote assessment to {assessment_file}",
            "assessment_id": assessment_id,
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to write assessment: {str(e)}",
        }


def write_directive_result(
    repository_path: str,
    directive_id: str,
    directive_data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Write a directive result to a timestamped JSON file.
    
    Args:
        repository_path: Path to the repository root.
        directive_id: ID of the directive.
        directive_data: Directive result data dictionary.
    
    Returns:
        A dictionary indicating success, the path to the directive file, and directive ID.
    """
    repo_path = Path(repository_path)
    directives_dir = repo_path / "docs" / "directives"
    directives_dir.mkdir(parents=True, exist_ok=True)
    
    # Write directive to file
    directive_file = directives_dir / f"{directive_id}.json"
    
    try:
        directive_file.write_text(json.dumps(directive_data, indent=2, default=str), encoding="utf-8")
        return {
            "success": True,
            "message": f"Wrote directive to {directive_file}",
            "directive_id": directive_id,
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to write directive: {str(e)}",
        }
