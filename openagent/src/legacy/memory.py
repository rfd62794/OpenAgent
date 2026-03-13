import json
import os
from pathlib import Path

class MemoryStore:
    def __init__(self, memory_dir: Path) -> None:
        self.memory_dir = Path(memory_dir)
        self.blackboard: dict = {
            "repo_profile": {},
            "global_habits": "",
            "session_notes": [],
        }

    def load_repo(self, repo_path: Path) -> dict:
        repo_name = repo_path.name.lower().replace(" ", "_").strip("/\\")
        profile_path = self.memory_dir / "repos" / f"{repo_name}.json"
        
        import datetime
        now_date = datetime.datetime.now().strftime('%Y-%m-%d')
        
        if profile_path.exists():
            with open(profile_path, "r", encoding="utf-8") as f:
                profile = json.load(f)
            # Ensure required keys exist if loading from an old incomplete profile
            profile.setdefault("repo_name", repo_path.name)
            profile.setdefault("repo_path", str(repo_path.absolute()))
            profile.setdefault("first_visited", now_date)
            profile.setdefault("visit_count", 0)
            profile.setdefault("phase_history", [])
            profile.setdefault("known_test_floor", 0)
            profile.setdefault("notes", "")
        else:
            profile = {
                "repo_name": repo_path.name,
                "repo_path": str(repo_path.absolute()),
                "first_visited": now_date,
                "last_visited": now_date,
                "visit_count": 0,
                "phase_history": [],
                "known_test_floor": 0,
                "notes": ""
            }
        
        profile["last_visited"] = now_date
        profile["visit_count"] += 1
        
        self.blackboard["repo_profile"] = profile
        
        habits_path = self.memory_dir / "global" / "habits.md"
        if habits_path.exists():
            self.blackboard["global_habits"] = habits_path.read_text(encoding="utf-8")
        else:
            self.blackboard["global_habits"] = ""
            
        return self.blackboard

    def update_repo(self, assessment: dict) -> None:
        profile = self.get_profile()
        phase = assessment.get("phase_current", "")
        if phase and (not profile["phase_history"] or profile["phase_history"][-1] != phase):
            profile["phase_history"].append(phase)
            
        profile["known_test_floor"] = assessment.get("test_floor", {}).get("passing", profile.get("known_test_floor", 0))
        
        import datetime
        profile["last_visited"] = datetime.datetime.now().strftime('%Y-%m-%d')

    def flush_repo(self) -> None:
        profile = self.get_profile()
        repo_name = Path(profile["repo_path"]).name.lower().replace(" ", "_").strip("/\\")
        
        repos_dir = self.memory_dir / "repos"
        repos_dir.mkdir(parents=True, exist_ok=True)
        
        final_path = repos_dir / f"{repo_name}.json"
        tmp_path = repos_dir / f"{repo_name}.tmp"
        
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2)
            
        os.replace(tmp_path, final_path)

    def get_habits(self) -> str:
        return self.blackboard.get("global_habits", "")

    def get_profile(self) -> dict:
        if not self.blackboard.get("repo_profile"):
            raise RuntimeError("load_repo() must be called before accessing profile.")
        return self.blackboard["repo_profile"]
