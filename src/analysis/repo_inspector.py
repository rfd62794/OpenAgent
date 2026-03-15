"""
Advanced Repository Inspector: Deep introspection of codebase state.
"""

import json
from pathlib import Path
from typing import Dict, Any, List
from .repo_inventory import RepositoryInventory

class RepositoryInspector:
    """
    Deep introspection of repository structure and code state.
    Wraps and extends RepositoryInventory for the advanced analysis pipeline.
    """
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.inventory_manager = RepositoryInventory(repo_path)
    
    def inspect_all(self) -> Dict[str, Any]:
        """
        Perform a comprehensive inspection of the entire repository.
        
        Returns a dictionary containing:
        - structure: directory tree and file lists
        - code_state: specific information about agents, models, and core modules
        - documentation: summaries of available docs
        - issues: identified gaps and technical debt
        """
        # Get base inventory data
        base_data = self.inventory_manager.analyze_full()
        
        # Enhance with deep code state analysis
        code_state = self._analyze_code_state(base_data)
        
        # Final combined report
        return {
            "repository": str(self.repo_path),
            "structure": base_data.get("structure", {}),
            "code_state": code_state,
            "issues": base_data.get("issues", {}),
            "statistics": base_data.get("statistics", {}),
            "critical_paths": base_data.get("critical_paths", {}),
        }
    
    def _analyze_code_state(self, base_data: Dict[str, Any]) -> Dict[str, Any]:
        """Deep analysis of specific code components."""
        code_state = {
            "agent_files": [],
            "model_files": [],
            "orchestration_files": [],
            "tool_files": [],
            "legacy_files": [],
            "module_metrics": {},
        }
        
        by_dir = base_data.get("structure", {}).get("by_directory", {})
        
        # Categorize known components
        if "src/agents" in by_dir:
            code_state["agent_files"] = by_dir["src/agents"]
        if "src/models" in by_dir:
            code_state["model_files"] = by_dir["src/models"]
        if "src/orchestration" in by_dir:
            code_state["orchestration_files"] = by_dir["src/orchestration"]
        if "src/tools" in by_dir:
            code_state["tool_files"] = by_dir["src/tools"]
            
        # Look for legacy components
        for dir_path, files in by_dir.items():
            if "legacy" in dir_path:
                code_state["legacy_files"].extend([f"{dir_path}/{f}" for f in files])
        
        # Basic metrics for core modules
        src_path = self.repo_path / "src"
        exclusions = ["__pycache__", ".venv", ".git", "node_modules", "dist", "build"]
        
        if src_path.exists():
            for py_file in src_path.rglob("*.py"):
                rel_path = py_file.relative_to(self.repo_path).as_posix()
                if any(ex in rel_path for ex in exclusions):
                    continue
                    
                try:
                    lines = py_file.read_text(encoding="utf-8").splitlines()
                    code_state["module_metrics"][rel_path] = {
                        "loc": len(lines),
                        "imports": len([l for l in lines if l.strip().startswith(("import ", "from "))]),
                        "classes": len([l for l in lines if l.strip().startswith("class ")]),
                        "functions": len([l for l in lines if l.strip().startswith("def ")]),
                    }
                except:
                    pass
                    
        return code_state
