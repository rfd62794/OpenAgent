import os
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from .repo_inventory import RepositoryInventory
from ..utils.logger import get_logger

class ValidationError(Exception):
    """Repository validation error"""
    pass

class RepositoryValidator:
    """Validates repository before analysis"""
    
    @staticmethod
    def validate_repo_path(repo_path: str) -> Path:
        """Validate repository path exists and is readable"""
        path = Path(repo_path)
        
        if not path.exists():
            raise ValidationError(f"Repository path does not exist: {repo_path}")
        
        if not path.is_dir():
            raise ValidationError(f"Path is not a directory: {repo_path}")
        
        if not os.access(path, os.R_OK):
            raise ValidationError(f"No read permission on repository: {repo_path}")
        
        return path
    
    @staticmethod
    def validate_file_readability(file_path: Path) -> bool:
        """Check if file is readable and valid UTF-8"""
        try:
            if not os.access(file_path, os.R_OK):
                return False
            
            # Try to detect if it's binary by reading a small chunk
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                if b'\x00' in chunk:
                    return False
            
            # Verify it's valid UTF-8
            file_path.read_text(encoding='utf-8')
            return True
        except (UnicodeDecodeError, PermissionError, OSError):
            return False
    
    @staticmethod
    def safe_read_file(file_path: Path, max_size: int = 1_000_000) -> Optional[str]:
        """Safely read file with size limits"""
        try:
            size = file_path.stat().st_size
            if size > max_size:
                return None
            
            return file_path.read_text(encoding='utf-8')
        except Exception:
            return None

class RepositoryInspector:
    """
    Deep introspection of repository structure and code state with safety checks.
    """
    
    def __init__(self, repo_path: str):
        self.repo_path = RepositoryValidator.validate_repo_path(repo_path)
        self.inventory_manager = RepositoryInventory(str(self.repo_path))
        self.logger = get_logger()
    
    def inspect_all(self) -> Dict[str, Any]:
        """Safe repository inspection"""
        try:
            self.logger.log_operation("Repository Inspection", "start", {"path": str(self.repo_path)})
            
            # Get base inventory data
            base_data = self.inventory_manager.analyze_full()
            
            # Enhance with deep code state analysis
            code_state = self._analyze_code_state(base_data)
            
            self.logger.log_operation("Repository Inspection", "success", {"path": str(self.repo_path)})
            
            return {
                "repository": str(self.repo_path),
                "status": "success",
                "structure": base_data.get("structure", {}),
                "code_state": code_state,
                "issues": base_data.get("issues", {}),
                "statistics": base_data.get("statistics", {}),
                "critical_paths": base_data.get("critical_paths", {}),
            }
        except Exception as e:
            self.logger.log_operation("Repository Inspection", "error", {"path": str(self.repo_path), "error": str(e)})
            return {
                "repository": str(self.repo_path),
                "status": "error",
                "error": str(e),
            }
    
    def _analyze_code_state(self, base_data: Dict[str, Any]) -> Dict[str, Any]:
        """Deep analysis of specific code components with safety checks."""
        print("  - Analyzing code state...")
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
            
        print(f"  - Categorized {len(code_state['agent_files'])} agents, {len(code_state['model_files'])} models")

        # Look for legacy components
        for dir_path, files in by_dir.items():
            if "legacy" in dir_path:
                code_state["legacy_files"].extend([f"{dir_path}/{f}" for f in files])
        
        # Basic metrics for core modules
        src_path = self.repo_path / "src"
        exclusions = ["__pycache__", ".venv", ".git", "node_modules", "dist", "build"]
        
        if src_path.exists():
            print("  - Calculating module metrics...")
            for py_file in src_path.rglob("*.py"):
                rel_path = py_file.relative_to(self.repo_path).as_posix()
                if any(ex in rel_path for ex in exclusions):
                    continue
                
                # Use validator for safety
                if not RepositoryValidator.validate_file_readability(py_file):
                    continue
                    
                content = RepositoryValidator.safe_read_file(py_file)
                if content is None:
                    continue
                    
                try:
                    lines = content.splitlines()
                    code_state["module_metrics"][rel_path] = {
                        "loc": len(lines),
                        "imports": len([l for l in lines if l.strip().startswith(("import ", "from "))]),
                        "classes": len([l for l in lines if l.strip().startswith("class ")]),
                        "functions": len([l for l in lines if l.strip().startswith("def ")]),
                    }
                except Exception as e:
                    self.logger.log_operation("Code State Analysis", "debug", {"file": str(py_file), "error": str(e)})
            print(f"  - Processed metrics for {len(code_state['module_metrics'])} modules")
                    
        return code_state
