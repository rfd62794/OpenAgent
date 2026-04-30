from openagent.legacy.bootstrap import BootstrapReport

def test_bootstrap_report_on_missing_contract():
    report = BootstrapReport("/dummy")
    assert "=== OpenAgent Bootstrap Report ===" in report.generate()

def test_bootstrap_lists_missing_files():
    report = BootstrapReport("/dummy")
    missing = report.get_missing_files()
    assert "AGENT_CONTRACT.md" in missing
    assert "docs/state/current.md" in missing

def test_bootstrap_writes_report_file(tmp_path):
    report = BootstrapReport(str(tmp_path))
    out = report.run()
    assert (tmp_path / "BOOTSTRAP_REPORT.md").exists()

def test_bootstrap_report_contains_template_paths(tmp_path):
    report = BootstrapReport(str(tmp_path))
    out = report.run()
    assert "AGENT_CONTRACT_TEMPLATE.md" in out
    assert "CURRENT_STATE_SCHEMA.md" in out

def test_bootstrap_report_contains_action_block(tmp_path):
    report = BootstrapReport(str(tmp_path))
    out = report.run()
    assert "ACTION — paste this block" in out
    assert str(tmp_path) in out

def test_bootstrap_report_overwrites_existing(tmp_path):
    report_file = tmp_path / "BOOTSTRAP_REPORT.md"
    report_file.write_text("old content", encoding="utf-8")
    report = BootstrapReport(str(tmp_path))
    report.run()
    content = report_file.read_text(encoding="utf-8")
    assert "old content" not in content
    assert "=== OpenAgent Bootstrap Report ===" in content

def test_bootstrap_report_paths_are_absolute(tmp_path):
    report = BootstrapReport(str(tmp_path))
    out = report.run()
    from openagent.legacy.bootstrap import AGENT_CONTRACT_TEMPLATE, CURRENT_STATE_SCHEMA
    import os
    assert os.path.isabs(str(AGENT_CONTRACT_TEMPLATE))
    assert os.path.isabs(str(CURRENT_STATE_SCHEMA))
    assert str(AGENT_CONTRACT_TEMPLATE) in out
    assert str(CURRENT_STATE_SCHEMA) in out
