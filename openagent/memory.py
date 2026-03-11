import os
import json
from datetime import datetime

class MemoryStore:
    def __init__(self, openagent_path: str):
        self.openagent_path = openagent_path

    def load_repo_profile(self, repo_name: str, repo_path: str):
        profile_path = os.path.join(self.openagent_path, "memory", "repos", f"{repo_name}.json")
        os.makedirs(os.path.dirname(profile_path), exist_ok=True)
        if not os.path.exists(profile_path):
            profile = {
                "repo_name": repo_name,
                "first_visited": datetime.now().isoformat(),
                "last_visited": datetime.now().isoformat(),
            }
            with open(profile_path, "w") as f:
                json.dump(profile, f)
            return profile
        else:
            with open(profile_path, "r") as f:
                profile = json.load(f)
            profile["last_visited"] = datetime.now().isoformat()
            with open(profile_path, "w") as f:
                json.dump(profile, f)
            return profile

    def load_global_habits(self):
        habits_path = os.path.join(self.openagent_path, "memory", "global", "habits.md")
        os.makedirs(os.path.dirname(habits_path), exist_ok=True)
        if not os.path.exists(habits_path):
            with open(habits_path, "w", encoding="utf-8") as f:
                f.write("# Global Habits\n")
        return {"loaded": True}
