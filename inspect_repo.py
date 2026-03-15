"""
Complete repository state inspection.
Generates a human-readable report of current condition.
"""

import json
from pathlib import Path
from collections import defaultdict
import subprocess


def inspect_repo():
    """Comprehensive repository inspection"""
    
    repo = Path(".")
    
    report = {
        "STRUCTURE": inspect_structure(repo),
        "DOCUMENTATION": inspect_documentation(repo),
        "CODE_STATE": inspect_code_state(repo),
        "ISSUES_BLOCKERS": inspect_issues(repo),
        "GIT_STATE": inspect_git(repo),
    }
    
    return report


def inspect_structure(repo: Path) -> dict:
    """What's the directory structure?"""
    
    structure = {}
    for item in repo.iterdir():
        if item.name.startswith(".") or item.name in ["__pycache__", ".venv", "node_modules"]:
            continue
        
        if item.is_dir():
            file_count = len(list(item.rglob("*")))
            structure[f"📁 {item.name}/"] = f"{file_count} items"
        else:
            structure[f"📄 {item.name}"] = item.stat().st_size
    
    return structure


def inspect_documentation(repo: Path) -> dict:
    """What documentation exists?"""
    
    docs = {
        "STRATEGIC": [],
        "ARCHITECTURAL": [],
        "IMPLEMENTATION": [],
        "ADR": [],
        "ROADMAPS": [],
        "STATE": [],
    }
    
    for md_file in repo.rglob("*.md"):
        rel_path = str(md_file.relative_to(repo))
        
        try:
            content = md_file.read_text(encoding='utf-8', errors='ignore')
            content_upper = content.upper()
            
            if "ADR" in str(md_file).upper() or "ADR" in content_upper:
                docs["ADR"].append(rel_path)
            elif "ARCHITECT" in content_upper:
                docs["ARCHITECTURAL"].append(rel_path)
            elif "ROADMAP" in str(md_file).upper():
                docs["ROADMAPS"].append(rel_path)
            elif "current" in str(md_file).lower():
                docs["STATE"].append(rel_path)
            elif "VISION" in str(md_file).upper() or "SPEC" in str(md_file).upper():
                docs["STRATEGIC"].append(rel_path)
            else:
                docs["IMPLEMENTATION"].append(rel_path)
        except Exception as e:
            docs["IMPLEMENTATION"].append(f"{rel_path} (Error reading: {e})")
    
    return docs


def inspect_code_state(repo: Path) -> dict:
    """What code exists and in what state?"""
    
    py_files = list(repo.rglob("*.py"))
    
    return {
        "total_python_files": len(py_files),
        "agent_files": [str(f.relative_to(repo)) for f in py_files if "agent" in f.name.lower()],
        "model_files": [str(f.relative_to(repo)) for f in py_files if "model" in f.name.lower()],
        "orchestration_files": [str(f.relative_to(repo)) for f in py_files if "orchestration" in f.name.lower()],
        "test_files": [str(f.relative_to(repo)) for f in py_files if "test" in f.name.lower()],
        "cli_files": [str(f.relative_to(repo)) for f in py_files if "cli" in f.name.lower()],
    }


def inspect_issues(repo: Path) -> dict:
    """What's broken or missing?"""
    
    issues = []
    warnings = []
    
    # Check for TODO/FIXME/BUG
    todo_count = 0
    for py_file in repo.rglob("*.py"):
        if ".venv" in str(py_file) or "__pycache__" in str(py_file):
            continue
        try:
            content = py_file.read_text(encoding='utf-8', errors='ignore')
            if "TODO" in content or "FIXME" in content:
                todo_count += 1
        except:
            continue
    
    if todo_count > 0:
        issues.append(f"⚠️  {todo_count} files have TODO/FIXME comments")
    
    # Check critical files
    critical = {
        "src/main.py": "Entry point",
        "pyproject.toml": "Project config",
        "tests/": "Test suite",
        "AGENT_CONTRACT.md": "Agent contract",
        "CONSTITUTION.md": "Project Constitution"
    }
    
    for path, desc in critical.items():
        full_path = repo / path
        if not full_path.exists():
            warnings.append(f"Missing: {path} ({desc})")
    
    # Check git state
    git_dir = repo / ".git"
    if not git_dir.exists():
        warnings.append("Not a git repository")
    
    return {
        "issues": issues,
        "warnings": warnings,
        "todo_files": todo_count,
    }


def inspect_git(repo: Path) -> dict:
    """Git state and history"""
    
    git_info = {}
    
    try:
        # Current branch
        result = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=str(repo.absolute()),
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            git_info["current_branch"] = result.stdout.strip()
        
        # Last 10 commits
        result = subprocess.run(
            ["git", "log", "--oneline", "-10"],
            cwd=str(repo.absolute()),
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            git_info["recent_commits"] = result.stdout.strip().split("\n")
        
        # Status
        result = subprocess.run(
            ["git", "status", "--short"],
            cwd=str(repo.absolute()),
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            git_info["uncommitted_changes"] = result.stdout.strip().split("\n") if result.stdout.strip() else []
    
    except Exception as e:
        git_info["git_available"] = False
        git_info["error"] = str(e)
    
    return git_info


def print_report(report: dict):
    """Print readable report"""
    
    print("\n" + "="*80)
    print("REPOSITORY STATE INSPECTION REPORT")
    print("="*80)
    
    # Structure
    print("\n📂 DIRECTORY STRUCTURE")
    print("-" * 80)
    for name, info in report["STRUCTURE"].items():
        print(f"  {name:40} {info}")
    
    # Documentation
    print("\n📚 DOCUMENTATION")
    print("-" * 80)
    docs = report["DOCUMENTATION"]
    for category, files in docs.items():
        if files:
            print(f"  {category}:")
            for f in files[:5]:  # Show first 5
                print(f"    • {f}")
            if len(files) > 5:
                print(f"    ... and {len(files) - 5} more")
    
    # Code State
    print("\n💻 CODE STATE")
    print("-" * 80)
    code = report["CODE_STATE"]
    print(f"  Total Python Files: {code['total_python_files']}")
    print(f"  Agent Files: {len(code['agent_files'])}")
    print(f"  Model Files: {len(code['model_files'])}")
    print(f"  Orchestration Files: {len(code['orchestration_files'])}")
    print(f"  Test Files: {len(code['test_files'])}")
    print(f"  CLI Files: {len(code['cli_files'])}")
    
    if code['agent_files']:
        print(f"\n  Agents found:")
        for f in code['agent_files'][:10]:
            print(f"    • {f}")
    
    # Issues
    print("\n⚠️  ISSUES & WARNINGS")
    print("-" * 80)
    issues = report["ISSUES_BLOCKERS"]
    
    if issues["warnings"]:
        print("  Warnings:")
        for w in issues["warnings"]:
            print(f"    ⚠️  {w}")
    
    if issues["issues"]:
        print("\n  Issues:")
        for i in issues["issues"]:
            print(f"    🔴 {i}")
    
    # Git
    print("\n🔧 GIT STATE")
    print("-" * 80)
    git = report["GIT_STATE"]
    if "current_branch" in git:
        print(f"  Current Branch: {git['current_branch']}")
    
    if "recent_commits" in git:
        print(f"  Recent Commits:")
        for commit in git['recent_commits'][:5]:
            print(f"    • {commit}")
    
    if git.get("uncommitted_changes"):
        print(f"\n  Uncommitted Changes:")
        for change in git['uncommitted_changes'][:5]:
            print(f"    {change}")
    
    print("\n" + "="*80)
    print("END REPORT")
    print("="*80)


if __name__ == "__main__":
    report = inspect_repo()
    print_report(report)
    
    # Also save as JSON
    with open("repo_inspection_report.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    
    print("\n✅ Detailed report saved to: repo_inspection_report.json")
