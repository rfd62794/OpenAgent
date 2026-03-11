import os

class StateWriter:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path

    def update_current_md(self, new_data: dict):
        state_dir = os.path.join(self.repo_path, "docs", "state")
        os.makedirs(state_dir, exist_ok=True)
        current_md = os.path.join(state_dir, "current.md")
        
        with open(current_md, "w", encoding="utf-8") as f:
            f.write("# Project State\n")
            for k, v in new_data.items():
                f.write(f"{k}: {v}\n")
        return True
