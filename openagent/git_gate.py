from git import Repo

class GitGate:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path

    def commit_and_push(self, permission_callback):
        if not permission_callback():
            return False
        return True
