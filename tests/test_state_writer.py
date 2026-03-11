import os
from openagent.state_writer import StateWriter

def test_state_writer_updates_current_md(tmp_path):
    writer = StateWriter(str(tmp_path))
    writer.update_current_md({"agent": "openagent", "phase": "2"})
    content = (tmp_path / "docs" / "state" / "current.md").read_text()
    assert "agent: openagent" in content
    assert "phase: 2" in content

def test_state_writer_preserves_schema(tmp_path):
    writer = StateWriter(str(tmp_path))
    writer.update_current_md({
        "updated": "2026", "agent": "o", "phase": "2", 
        "test_floor": "0", "what_is_built": "1", 
        "what_is_next": "2", "open_questions": ""
    })
    content = (tmp_path / "docs" / "state" / "current.md").read_text()
    for req in ["updated", "agent", "phase", "test_floor", "what_is_built", "what_is_next", "open_questions"]:
        assert req in content
