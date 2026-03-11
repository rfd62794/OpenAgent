from openagent.scope_guard import ScopeGuard

def test_scope_guard_blocks_failing_tests():
    guard = ScopeGuard()
    assert guard.check_floor({"test_floor": {"passing": 10, "failing": 1, "skipped": 0}}) is False

def test_scope_guard_blocks_skipped_tests():
    guard = ScopeGuard()
    assert guard.check_floor({"test_floor": {"passing": 10, "failing": 0, "skipped": 1}}) is False

def test_scope_guard_passes_clean_floor():
    guard = ScopeGuard()
    assert guard.check_floor({"test_floor": {"passing": 10, "failing": 0, "skipped": 0}}) is True
