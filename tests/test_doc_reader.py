import os
from openagent.legacy.doc_reader import DocReader

def test_doc_reader_finds_agent_contract(tmp_path):
    (tmp_path / "AGENT_CONTRACT.md").write_text("contract")
    reader = DocReader(str(tmp_path))
    assert reader.read_agent_contract() == "contract"

def test_doc_reader_missing_contract_returns_none(tmp_path):
    reader = DocReader(str(tmp_path))
    assert reader.read_agent_contract() is None

def test_doc_reader_parses_current_md(tmp_path):
    state_dir = tmp_path / "docs" / "state"
    state_dir.mkdir(parents=True)
    (state_dir / "current.md").write_text("dummy")
    
    reader = DocReader(str(tmp_path))
    result = reader.read_current_md()
    
    required_fields = ["updated", "agent", "phase", "test_floor", "what_is_built", "what_is_next", "open_questions"]
    for f in required_fields:
        assert f in result
