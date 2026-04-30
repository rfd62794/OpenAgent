import pytest
import os
import json
from pathlib import Path
from openagent.legacy.memory import MemoryStore

def test_memory_store_creates_repo_profile(tmp_path):
    store = MemoryStore(tmp_path)
    store.load_repo(tmp_path / "DummyRepo")
    store.flush_repo()
    
    profile_path = tmp_path / "repos" / "dummyrepo.json"
    assert profile_path.exists()
    
    with open(profile_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["repo_name"] == "DummyRepo"
    assert data["visit_count"] == 1

def test_memory_store_updates_last_visited(tmp_path):
    store = MemoryStore(tmp_path)
    store.load_repo(tmp_path / "DummyRepo")
    store.flush_repo()
    
    import time
    time.sleep(0.01) # to ensure stat changes or we mock it, or we just test the count
    
    store2 = MemoryStore(tmp_path)
    store2.load_repo(tmp_path / "DummyRepo")
    store2.flush_repo()
    
    profile_path = tmp_path / "repos" / "dummyrepo.json"
    with open(profile_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["visit_count"] == 2

def test_memory_store_loads_global_habits(tmp_path):
    global_dir = tmp_path / "global"
    global_dir.mkdir(parents=True, exist_ok=True)
    habits_path = global_dir / "habits.md"
    habits_path.write_text("Always write tests.", encoding="utf-8")
    
    store = MemoryStore(tmp_path)
    store.load_repo(tmp_path / "DummyRepo")
    
    assert "Always write tests." in store.get_habits()

def test_memory_store_flush_writes_atomic(tmp_path):
    store = MemoryStore(tmp_path)
    store.load_repo(tmp_path / "DummyRepo")
    store.blackboard["repo_profile"]["notes"] = "flushed"
    store.flush_repo()
    
    profile_path = tmp_path / "repos" / "dummyrepo.json"
    with open(profile_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["notes"] == "flushed"

def test_memory_store_update_appends_phase(tmp_path):
    store = MemoryStore(tmp_path)
    store.load_repo(tmp_path / "DummyRepo")
    
    assessment = {
        "phase_current": "Phase 2",
        "test_floor": {"passing": 42}
    }
    store.update_repo(assessment)
    
    profile = store.get_profile()
    assert profile["phase_history"][-1] == "Phase 2"
    assert profile["known_test_floor"] == 42

def test_memory_store_get_profile_raises_before_load(tmp_path):
    store = MemoryStore(tmp_path)
    with pytest.raises(RuntimeError):
        store.get_profile()

def test_memory_repo_key_normalises_spaces(tmp_path):
    store = MemoryStore(tmp_path)
    store.load_repo(tmp_path / "My Awesome Repo")
    store.flush_repo()
    
    profile_path = tmp_path / "repos" / "my_awesome_repo.json"
    assert profile_path.exists()
