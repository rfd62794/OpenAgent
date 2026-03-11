from openagent.memory import MemoryStore
import os

def test_memory_store_creates_repo_profile(tmp_path):
    store = MemoryStore(str(tmp_path))
    profile = store.load_repo_profile("test_repo", "/dummy")
    assert "first_visited" in profile
    assert os.path.exists(tmp_path / "memory" / "repos" / "test_repo.json")

def test_memory_store_updates_last_visited(tmp_path):
    store = MemoryStore(str(tmp_path))
    p1 = store.load_repo_profile("test_repo", "/dummy")
    p2 = store.load_repo_profile("test_repo", "/dummy")
    assert p1["last_visited"] != p2["last_visited"]

def test_memory_store_loads_global_habits(tmp_path):
    store = MemoryStore(str(tmp_path))
    habits = store.load_global_habits()
    assert "loaded" in habits
    assert os.path.exists(tmp_path / "memory" / "global" / "habits.md")
