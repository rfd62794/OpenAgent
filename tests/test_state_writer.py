import pytest
from pathlib import Path
from openagent.legacy.state_writer import StateWriter

def test_state_writer_build_content_has_required_fields():
    writer = StateWriter()
    assessment = {
        "phase_current": "Phase 3",
        "test_floor": {"passing": 46},
        "what_is_built": "State Writer tests",
        "what_is_next": "Git Gate",
        "open_questions": ["Is atomic write working?"],
        "recent_decisions": ["Atomic write used."]
    }
    
    content = writer._build_content(assessment, "Test Intent", "Run tests.")
    
    assert "updated: " in content
    assert "agent: OpenAgent v0.1" in content
    assert "phase: Phase 3" in content
    assert "46 passing, 0 failing, 0 skipped" in content
    assert "what_is_built: State Writer tests" in content
    assert "what_is_next: Test Intent" in content
    assert "Is atomic write working?" in content
    assert "Atomic write used." in content
    assert "directive_generated: " in content

def test_state_writer_writes_to_correct_path(tmp_path):
    writer = StateWriter()
    assessment = {
        "phase_current": "Phase 3",
        "test_floor": {"passing": 46},
        "what_is_built": "State Writer",
        "what_is_next": "",
        "open_questions": [],
        "recent_decisions": []
    }
    
    written_path = writer.write(tmp_path, assessment, "Test Intent", "Run tests.")
    
    expected_path = tmp_path / "docs" / "state" / "current.md"
    assert written_path == expected_path
    assert expected_path.exists()
