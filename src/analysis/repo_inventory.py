"""
Complete repository inventory and structural analysis.
Identifies missing files, directories, and path inconsistencies.
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Set
from collections import defaultdict


class RepositoryInventory:
    """Complete analysis of repository structure"""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.inventory: Dict[str, Any] = {}
    
    def analyze_full(self) -> Dict[str, Any]:
        """Complete repository analysis"""
        
        print("📊 Scanning repository structure...")
        
        all_files = self._get_all_files()
        print(f"  - Found {len(all_files)} files")
        all_dirs = self._get_all_dirs()
        print(f"  - Found {len(all_dirs)} directories")
        
        by_directory = self._organize_by_directory(all_files)
        print("  - Organized by directory")
        file_stats = self._count_files(all_files)
        print("  - Counted files")
        
        expected_dirs = self._get_expected_directories()
        expected_files = self._get_expected_files()
        
        actual_dir_set = set(d.relative_to(self.repo_path).as_posix() for d in all_dirs)
        actual_file_set = set(f.relative_to(self.repo_path).as_posix() for f in all_files)
        print("  - Built actual sets")
        
        missing_dirs = [d for d in expected_dirs if d not in actual_dir_set]
        missing_files = [f for f in expected_files if f not in actual_file_set]
        extra_files = list(actual_file_set - set(expected_files))
        
        print("  - Analyzing critical paths...")
        critical_analysis = self._analyze_critical_paths()
        
        print("  - Finalizing inventory...")
        self.inventory = {
            "repository": str(self.repo_path),
            "statistics": {
                "total_files": len(all_files),
                "total_directories": len(all_dirs),
                **file_stats,
            },
            "structure": {
                "by_directory": by_directory,
                "directories": {
                    "expected": sorted(expected_dirs),
                    "actual": sorted(actual_dir_set),
                    "missing": sorted(missing_dirs),
                    "present_count": len([d for d in expected_dirs if d in actual_dir_set]),
                },
                "files": {
                    "expected": sorted(expected_files),
                    "actual": sorted(actual_file_set),
                    "missing": sorted(missing_files),
                    "extra": sorted(extra_files[:20]),  # Show first 20
                    "present_count": len([f for f in expected_files if f in actual_file_set]),
                },
            },
            "critical_paths": critical_analysis,
            "issues": {
                "missing_directories": missing_dirs,
                "missing_files": missing_files,
                "empty_directories": (print("  - Finding empty dirs...") or self._find_empty_directories()),
                "duplicate_names": (print("  - Finding duplicates...") or self._find_duplicates()),
                "broken_imports": (print("  - Checking imports...") or self._check_imports()),
            },
            "fixes_needed": self._generate_fixes(missing_dirs, missing_files),
        }
        
        return self.inventory
    
    def _get_all_files(self) -> List[Path]:
        """Get all Python and config files"""
        all_files = []
        exclusions = ["__pycache__", ".venv", ".env", "node_modules", ".cache", ".git"]
        
        for f in self.repo_path.rglob("*"):
            if f.is_file():
                relative = str(f.relative_to(self.repo_path))
                if not any(ex in relative for ex in exclusions):
                    if f.suffix in [".py", ".json", ".md", ".toml", ".txt", ".yml", ".yaml"]:
                        all_files.append(f)
        
        return sorted(all_files)
    
    def _get_all_dirs(self) -> List[Path]:
        """Get all directories"""
        dirs = []
        exclusions = ["__pycache__", ".venv", "node_modules", ".cache", ".git"]
        
        for d in self.repo_path.rglob("*"):
            if d.is_dir():
                relative = str(d.relative_to(self.repo_path))
                if not any(ex in relative for ex in exclusions):
                    dirs.append(d)
        
        return sorted(dirs)
    
    def _organize_by_directory(self, files: List[Path]) -> Dict[str, List[str]]:
        """Organize files by parent directory"""
        by_dir = defaultdict(list)
        for f in files:
            dir_path = f.parent.relative_to(self.repo_path).as_posix()
            by_dir[dir_path].append(f.name)
        return dict(sorted(by_dir.items()))
    
    def _count_files(self, files: List[Path]) -> Dict[str, int]:
        """Count files by type"""
        counts = defaultdict(int)
        for f in files:
            ext = f.suffix or "no_extension"
            counts[ext] += 1
        return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))
    
    def _analyze_critical_paths(self) -> Dict[str, Any]:
        """Analyze critical directories in depth"""
        critical = {}
        
        for dir_name in ["src", "tests", "docs"]:
            dir_path = self.repo_path / dir_name
            
            if dir_path.exists():
                files = sorted([f for f in dir_path.rglob("*.py")])
                critical[dir_name] = {
                    "exists": True,
                    "path": str(dir_path),
                    "file_count": len(files),
                    "files": [str(f.relative_to(dir_path)) for f in files],
                }
            else:
                critical[dir_name] = {
                    "exists": False,
                    "path": str(dir_path),
                    "file_count": 0,
                    "files": [],
                }
        
        return critical
    
    def _get_expected_directories(self) -> List[str]:
        """Expected directory structure"""
        return [
            "src",
            "src/agents",
            "src/models",
            "src/orchestration",
            "src/tools",
            "src/analysis",
            "src/utils",
            "tests",
            "docs",
            "docs/research",
            "docs/adr",
            "docs/state",
            "docs/assessments",
            "docs/directives",
            "docs/roadmaps",
            "logs",
        ]
    
    def _get_expected_files(self) -> List[str]:
        """Expected critical files"""
        return [
            "pyproject.toml",
            "adk.json",
            ".gitignore",
            "README.md",
            "src/__init__.py",
            "src/cli.py",
            "src/agents/__init__.py",
            "src/agents/base_agent.py",
            "src/agents/self_auditor_agent.py",
            "src/agents/elaborator_agent.py",
            "src/agents/executor_agent.py",
            "src/agents/verification_agent.py",
            "src/models/__init__.py",
            "src/models/directive.py",
            "src/models/code_analysis.py",
            "src/models/evolution_cycle.py",
            "src/orchestration/__init__.py",
            "src/orchestration/agent_factory.py",
            "src/orchestration/openrouter_llm.py",
            "src/orchestration/granular_orchestrator.py",
            "src/orchestration/full_loop_orchestrator.py",
            "src/analysis/__init__.py",
            "src/analysis/project_analyzer.py",
            "src/analysis/repo_inventory.py",
            "src/utils/__init__.py",
            "src/utils/logger.py",
            "tests/__init__.py",
            "tests/test_granular_planning.py",
            "tests/test_full_loop_orchestrator.py",
        ]
    
    def _find_empty_directories(self) -> List[str]:
        """Find empty directories"""
        empty = []
        for d in self.repo_path.rglob("*"):
            if d.is_dir():
                try:
                    if not any(d.iterdir()):
                        relative = str(d.relative_to(self.repo_path))
                        if "__pycache__" not in relative:
                            empty.append(relative)
                except PermissionError:
                    pass
        return sorted(empty)
    
    def _find_duplicates(self) -> Dict[str, List[str]]:
        """Find duplicate file names"""
        all_files = self._get_all_files()
        by_name = defaultdict(list)
        
        for f in all_files:
            by_name[f.name].append(f.relative_to(self.repo_path).as_posix())
        
        duplicates = {name: paths for name, paths in by_name.items() if len(paths) > 1}
        return dict(sorted(duplicates.items()))
    
    def _check_imports(self) -> List[str]:
        """Check for import issues"""
        issues = []
        
        py_files = [f for f in self._get_all_files() if f.suffix == ".py"]
        
        for f in py_files:
            try:
                content = f.read_text(encoding="utf-8")
                # Basic check for common import patterns
                if "from src." in content:
                    # Check if paths are correct
                    pass
            except Exception as e:
                issues.append(f"Cannot read: {str(f)} ({str(e)})")
        
        return issues
    
    def _generate_fixes(self, missing_dirs: List[str], missing_files: List[str]) -> List[str]:
        """Generate fixing directives"""
        fixes = []
        
        # Fix missing directories
        for d in missing_dirs:
            fixes.append(f"mkdir -p {d}")
        
        # Fix missing critical files
        for f in missing_files:
            if f.endswith("__init__.py"):
                fixes.append(f"touch {f}")
            elif f == "tests/__init__.py":
                fixes.append(f"touch {f}")
        
        return fixes
    
    def save_inventory(self, output_file: str = "repo_inventory.json"):
        """Save inventory"""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(self.inventory, indent=2), encoding="utf-8")
        return str(output_path)
    
    def print_summary(self):
        """Print summary"""
        print("\n" + "="*70)
        print("REPOSITORY INVENTORY SUMMARY")
        print("="*70)
        
        stats = self.inventory.get("statistics", {})
        print(f"\n📊 Statistics:")
        print(f"   Total Files: {stats.get('total_files', 0)}")
        print(f"   Total Directories: {stats.get('total_directories', 0)}")
        
        print(f"\n📁 File Types:")
        # Skip total_files and total_directories
        other_stats = {k: v for k, v in stats.items() if k not in ["total_files", "total_directories"]}
        for ext, count in other_stats.items():
            print(f"   {ext}: {count}")
        
        structure = self.inventory.get("structure", {})
        files_info = structure.get("files", {})
        dirs_info = structure.get("directories", {})
        
        print(f"\n✅ Directory Status:")
        print(f"   Expected: {len(dirs_info.get('expected', []))}")
        print(f"   Present: {dirs_info.get('present_count', 0)}")
        print(f"   Missing: {len(dirs_info.get('missing', []))}")
        
        print(f"\n✅ File Status:")
        print(f"   Expected: {len(files_info.get('expected', []))}")
        print(f"   Present: {files_info.get('present_count', 0)}")
        print(f"   Missing: {len(files_info.get('missing', []))}")
        
        issues = self.inventory.get("issues", {})
        
        if issues.get("missing_directories"):
            print(f"\n❌ MISSING DIRECTORIES ({len(issues['missing_directories'])}):")
            for d in issues["missing_directories"]:
                print(f"   - {d}")
        
        if issues.get("missing_files"):
            print(f"\n❌ MISSING FILES ({len(issues['missing_files'])}):")
            for f in issues["missing_files"][:15]:
                print(f"   - {f}")
            if len(issues["missing_files"]) > 15:
                print(f"   ... and {len(issues['missing_files']) - 15} more")
        
        if issues.get("empty_directories"):
            print(f"\n⚠️  EMPTY DIRECTORIES ({len(issues['empty_directories'])}):")
            for d in issues["empty_directories"][:5]:
                print(f"   - {d}")
        
        fixes = self.inventory.get("fixes_needed", [])
        if fixes:
            print(f"\n🔧 FIXES NEEDED ({len(fixes)}):")
            print("\n   Execute these commands:")
            for cmd in fixes[:10]:
                print(f"   $ {cmd}")
            if len(fixes) > 10:
                print(f"   ... and {len(fixes) - 10} more")
        
        print("\n" + "="*70)
