import os
import ast
import subprocess
import sys

class RepoScanner:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path

    def scan(self):
        return {"file_tree": self._get_file_tree()}

    def _get_file_tree(self):
        tree = []
        for root, dirs, files in os.walk(self.repo_path):
            if '.git' in dirs:
                dirs.remove('.git')
            if '.venv' in dirs:
                dirs.remove('.venv')
            for file in files:
                tree.append(os.path.relpath(os.path.join(root, file), self.repo_path).replace("\\", "/"))
        return tree

    def extract_ast(self, file_path: str):
        full_path = os.path.join(self.repo_path, file_path)
        with open(full_path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=full_path)
        classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        return {"classes": classes}

    def collect_tests(self):
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "--collect-only", "-q"],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            lines = [line.strip() for line in result.stdout.split('\n') if line.strip()]
            return lines
        except Exception:
            return []
