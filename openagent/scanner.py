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
            if '__pycache__' in dirs:
                dirs.remove('__pycache__')
            for file in files:
                tree.append(os.path.relpath(os.path.join(root, file), self.repo_path).replace("\\", "/"))

        test_files = [f for f in tree if f.startswith('tests/') and f.endswith('.py')]
        py_files = [f for f in tree if f.endswith('.py') and f not in test_files]
        config_files = [f for f in tree if f in ["pyproject.toml", ".env.example", "Cargo.toml"]]
        doc_files = [f for f in tree if f in ["README.md", "AGENT_CONTRACT.md", "docs/state/current.md", "current.md"]]
        
        handled = set(test_files + py_files + config_files + doc_files)
        other_files = [f for f in tree if f not in handled]
        
        limit = 60
        budget_for_others = max(0, limit - len(test_files))
        
        part_py = py_files[:budget_for_others]
        budget_for_others -= len(part_py)
        
        part_config = config_files[:budget_for_others]
        budget_for_others -= len(part_config)
        
        part_doc = doc_files[:budget_for_others]
        budget_for_others -= len(part_doc)
        
        part_other = other_files[:budget_for_others]
        
        final_tree = part_py + test_files + part_config + part_doc + part_other
        if len(tree) > limit:
            final_tree.append('... (truncated)')
            
        return final_tree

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
