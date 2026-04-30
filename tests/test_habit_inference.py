import pytest
from datetime import date, timedelta
import json
import os
from unittest.mock import MagicMock

from openagent.legacy.habit_store import HabitStore
from openagent.legacy.habit_engine import HabitEngine, compute_weight

# --- compute_weight tests ---

def test_compute_weight_today_is_1_0():
    today = date(2026, 3, 11)
    run_date_str = "2026-03-11"
    assert compute_weight(run_date_str, today=today) == 1.0

def test_compute_weight_15_days_is_0_5():
    today = date(2026, 3, 11)
    run_date_str = "2026-02-24" # 15 days ago
    assert compute_weight(run_date_str, today=today) == 0.5

def test_compute_weight_30_days_is_0_0():
    today = date(2026, 3, 11)
    run_date_str = "2026-02-09" # exactly 30 days ago
    assert compute_weight(run_date_str, today=today) == 0.0

def test_compute_weight_31_days_is_0_0():
    today = date(2026, 3, 11)
    run_date_str = "2026-02-08" # 31 days ago (floor at 0)
    assert compute_weight(run_date_str, today=today) == 0.0

# --- HabitStore tests ---

def test_habit_store_append_and_load(tmp_path):
    store = HabitStore(tmp_path)
    entry = {
        "date": "2026-03-11",
        "repo": "OpenAgent",
        "intent": "test intent",
        "phase": "Phase 6",
        "files_in_scope": ["cli.py"],
        "test_floor": 58,
        "scope_clean": True
    }
    store.append_run(entry)
    history = store.load_history()
    assert len(history) == 1
    assert history[0]["intent"] == "test intent"

def test_habit_store_load_skips_malformed_lines(tmp_path):
    store = HabitStore(tmp_path)
    store.global_dir.mkdir(parents=True, exist_ok=True)
    with open(store.history_path, 'w', encoding='utf-8') as f:
        f.write('{"valid": "json"}\n')
        f.write('malformed garbage\n')
        f.write('{"also_valid": True}\n') # technically invalid JSON (True needs lowercase)
        f.write('{"another": "valid"}\n')
        
    history = store.load_history()
    # Should only read the strictly valid JSON ones
    assert len(history) == 2

def test_habit_store_write_habits_atomic(tmp_path):
    store = HabitStore(tmp_path)
    content = "test habit"
    store.write_habits(content)
    # Verify .md exists and .md.tmp doesn't (atomic finalize)
    assert store.habits_path.exists()
    assert not store.habits_path.with_suffix('.md.tmp').exists()
    assert store.read_habits() == "test habit"

def test_habit_store_write_habits_rejects_empty(tmp_path):
    store = HabitStore(tmp_path)
    with pytest.raises(ValueError):
        store.write_habits("")

# --- HabitEngine tests ---

def test_habit_engine_infer_returns_none_below_threshold(tmp_path):
    store = HabitStore(tmp_path)
    router_mock = MagicMock()
    # Add only 2 runs
    store.append_run({"date": "2026-03-11", "repo": "A", "intent": "i1", "phase": "P1", "files_in_scope": [], "test_floor": 1, "scope_clean": True})
    store.append_run({"date": "2026-03-11", "repo": "A", "intent": "i1", "phase": "P1", "files_in_scope": [], "test_floor": 1, "scope_clean": True})
    
    engine = HabitEngine(store, router_mock)
    # Should return None and not call router because history < 3
    result = engine.infer(today=date(2026, 3, 11))
    assert result is None
    router_mock.get_model.assert_not_called()

def test_habit_engine_build_summary_contains_pattern_data(tmp_path):
    store = HabitStore(tmp_path) # Need a valid path to avoid NoneType division
    engine = HabitEngine(store, MagicMock())
    
    weighted_runs = [
        ({"intent": "foo keyword", "files_in_scope": ["base.py"], "scope_clean": True, "test_floor": 50, "repo": "R1"}, 1.0),
        ({"intent": "foo keyword", "files_in_scope": ["base.py"], "scope_clean": True, "test_floor": 50, "repo": "R1"}, 1.0)
    ]
    
    summary = engine.build_summary(weighted_runs, "CURRENT HABITS")
    assert "foo keyword" in summary
    assert "base.py" in summary
    assert "100%" in summary # Scope clean rate
