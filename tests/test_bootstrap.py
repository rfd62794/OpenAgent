from openagent.bootstrap import BootstrapReport

def test_bootstrap_report_on_missing_contract():
    report = BootstrapReport("/dummy")
    assert "=== OpenAgent Bootstrap Report ===" in report.generate()

def test_bootstrap_lists_missing_files():
    report = BootstrapReport("/dummy")
    missing = report.get_missing_files()
    assert "AGENT_CONTRACT.md" in missing
    assert "docs/state/current.md" in missing
