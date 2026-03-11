from openagent.scope_guard import ScopeGuard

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
    ok, flags = guard.intent_matches("We must refactor this.", "Update docs.")
    assert ok is False
    assert any("refactor language" in f for f in flags)

def test_scope_guard_intent_matches_passes_clean():
    guard = ScopeGuard()
    ok, flags = guard.intent_matches("Simple fix in main.", "Update main file.")
    assert ok is True
    assert len(flags) == 0

