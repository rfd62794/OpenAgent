from openagent.legacy.scope_guard import ScopeGuard

def test_scope_guard_blocks_failing_tests():
    guard = ScopeGuard()
    ok, _ = guard.check_floor({"test_floor": {"passing": 10, "failing": 1, "skipped": 0}})
    assert ok is False

def test_scope_guard_blocks_skipped_tests():
    guard = ScopeGuard()
    ok, _ = guard.check_floor({"test_floor": {"passing": 10, "failing": 0, "skipped": 1}})
    assert ok is False

def test_scope_guard_passes_clean_floor():
    guard = ScopeGuard()
    ok, _ = guard.check_floor({"test_floor": {"passing": 10, "failing": 0, "skipped": 0}})
    assert ok is True

def test_scope_guard_intent_matches_flags_refactor():
    guard = ScopeGuard()
    # Adding empty lists for backwards compatibility with the new Phase 4 signature
    ok, flags = guard.intent_matches("We must refactor this.", "Update docs.", [])
    assert ok is False
    assert any("refactor language" in f for f in flags)

def test_scope_guard_intent_matches_passes_clean():
    guard = ScopeGuard()
    # Adding a file list for the newly required 3rd param (files_in_scope)
    ok, flags = guard.intent_matches("Simple fix in main.py.", "Update main file.", ["main.py"])
    assert ok is True
    assert len(flags) == 0

def test_scope_guard_file_scope_flags_unknown_file():
    guard = ScopeGuard()
    ok, flags = guard.intent_matches("Modify openagent/new_file.py", "Intent", ["openagent/existing.py"])
    assert ok is False
    assert any("not in scope and not marked [NEW]" in f for f in flags)

def test_scope_guard_file_scope_passes_new_marker():
    guard = ScopeGuard()
    ok, flags = guard.intent_matches("Modify [NEW] openagent/new_file.py", "Intent", ["openagent/existing.py"])
    assert ok is True

def test_scope_guard_file_scope_skips_empty_scope_list():
    guard = ScopeGuard()
    ok, flags = guard.intent_matches("Modify openagent/new_file.py", "Intent", [])
    assert ok is True

def test_scope_guard_override_floor_returns_true():
    guard = ScopeGuard()
    ok, msg = guard.check_floor({"test_floor": {"passing": 10, "failing": 1, "skipped": 0}}, override=True, override_reason="Test")
    assert ok is True

def test_scope_guard_override_warning_contains_reason():
    guard = ScopeGuard()
    ok, msg = guard.check_floor({"test_floor": {"passing": 10, "failing": 1, "skipped": 0}}, override=True, override_reason="CustomReasonString")
    assert "CustomReasonString" in msg

def test_scope_guard_build_overreach_report_numbered():
    guard = ScopeGuard()
    report = guard.build_overreach_report(["Flag A", "Flag B"])
    assert "1. Flag A" in report
    assert "2. Flag B" in report

def test_scope_guard_empty_scope_logs_note():
    guard = ScopeGuard()
    ok, flags = guard.intent_matches("We must refactor this.", "We must refactor this.", [])
    assert ok is True
    assert any("NOTE: files_in_scope is empty" in f for f in flags)

