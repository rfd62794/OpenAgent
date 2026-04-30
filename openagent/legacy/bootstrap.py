from pathlib import Path
import datetime
import os

OPENAGENT_ROOT = Path(__file__).parent.parent
TEMPLATE_DIR = OPENAGENT_ROOT / 'contracts'
AGENT_CONTRACT_TEMPLATE = TEMPLATE_DIR / 'AGENT_CONTRACT_TEMPLATE.md'
CURRENT_STATE_SCHEMA = TEMPLATE_DIR / 'CURRENT_STATE_SCHEMA.md'

class BootstrapReport:
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.missing = []
        self.found = []
        self.tests_count = 0
        
        # Determine actual missing files/dirs
        expected = ["AGENT_CONTRACT.md", "docs/state/current.md", "docs/adr/", "docs/sdd/"]
        for e in expected:
            p = self.repo_path / e.strip("/")
            if not p.exists():
                self.missing.append(e)
            else:
                self.found.append(e)

        # Check for SOUL.md separately (not required for bootstrap)
        self.soul_md_exists = (self.repo_path / "SOUL.md").exists()

        if (self.repo_path / "README.md").exists():
            self.found.append("README.md")
        if (self.repo_path / "pyproject.toml").exists():
            self.found.append("pyproject.toml")
            
        tests_dir = self.repo_path / "tests"
        if tests_dir.exists():
            try:
                # very simple test collection just for bootstrap reporting
                self.tests_count = len(list(tests_dir.rglob("test_*.py")))
            except Exception:
                pass
            self.found.append(f"tests/  ({self.tests_count} tests collected)")

    def get_missing_files(self):
        return self.missing

    def generate(self):
        now_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        missing_lines = "\n".join([f"[ ] {m}" for m in self.missing])
        found_lines = "\n".join([f"[x] {f}" for f in self.found])
        
        report = f"""=== OpenAgent Bootstrap Report ===
Repo: {self.repo_path}
Generated: {now_date}

MISSING:
{missing_lines}

FOUND:
{found_lines}

ACTION — paste this block to your IDE coding agent:
---
Read these two files:
  {AGENT_CONTRACT_TEMPLATE}
  {CURRENT_STATE_SCHEMA}

Then create the following files in {self.repo_path}:
  AGENT_CONTRACT.md       — follow AGENT_CONTRACT_TEMPLATE.md exactly
  docs/state/current.md   — follow CURRENT_STATE_SCHEMA.md exactly
  docs/adr/               — empty directory, create .gitkeep
  docs/sdd/               — empty directory, create .gitkeep
---

This report has been written to: {self.repo_path / 'BOOTSTRAP_REPORT.md'}
"""
        
        # Add SOUL.md suggestion if missing
        if not self.soul_md_exists:
            report += """

── Architect Soul ──────────────────────────────
  No SOUL.md found.
  Run `openagent init` to personalize directive output.
  This helps OpenAgent generate directives shaped to your working style.
────────────────────────────────────────────────
"""
        
        return report

    def run(self):
        content = self.generate()
        report_path = self.repo_path / "BOOTSTRAP_REPORT.md"
        report_path.write_text(content, encoding="utf-8")
        return content
