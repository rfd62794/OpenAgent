class BootstrapReport:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path

    def get_missing_files(self):
        # Stub logic
        return ["AGENT_CONTRACT.md", "docs/state/current.md", "docs/adr/", "docs/sdd/"]

    def generate(self):
        return "=== OpenAgent Bootstrap Report ==="
