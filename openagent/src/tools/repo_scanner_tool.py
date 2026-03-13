"""
RepoScanner Tool: Scan repository structure and gather file inventory.

Wrapped from v0.1 scanner.py for ADK compatibility.
"""

from pathlib import Path
from typing import Optional, List, Dict, Any
from google.adk import tool
import json


@tool
def scan_repository(
    repository_path: str,
    include_hidden: bool = False,
    max_depth: int = 10,
) -> Dict[str, Any]:
    """
    Scan a repository and return its structure and file inventory.
    
    This tool analyzes a directory tree and provides:
    - Directory structure (up to max_depth levels)
    - File count by extension
    - Key file locations (SPEC.md, CONSTITUTION.md, etc.)
    - Python AST summary (if applicable)
    
    Args:
        repository_path: Absolute or relative path to the repository
        include_hidden: Whether to include hidden directories (default: False)
        max_depth: Maximum directory depth to traverse (default: 10)
    
    Returns:
        Dictionary containing:
        - structure: Directory tree representation
        - file_counts: Count of files by extension
        - key_files: Location of important files
        - python_modules: List of Python modules found
        - total_files: Total file count
        - total_dirs: Total directory count
    """
    repo_path = Path(repository_path)
    
    if not repo_path.exists():
        return {
            "error": f"Repository not found: {repository_path}",
            "success": False,
        }
    
    if not repo_path.is_dir():
        return {
            "error": f"Path is not a directory: {repository_path}",
            "success": False,
        }
    
    # Scan directory structure
    structure = _build_tree(repo_path, max_depth=max_depth, include_hidden=include_hidden)
    
    # Count files by extension
    file_counts = _count_files_by_extension(repo_path, include_hidden=include_hidden)
    
    # Find key files
    key_files = _find_key_files(repo_path)
    
    # Find Python modules
    python_modules = _find_python_modules(repo_path)
    
    # Count totals
    all_items = list(repo_path.rglob("*"))
    all_items = [f for f in all_items if (include_hidden or not any(part.startswith(".") for part in f.parts))]
    
    total_files = len([f for f in all_items if f.is_file()])
    total_dirs = len([f for f in all_items if f.is_dir()])
    
    return {
        "success": True,
        "repository_path": str(repo_path),
        "structure": structure,
        "file_counts": file_counts,
        "key_files": key_files,
        "python_modules": python_modules,
        "total_files": total_files,
        "total_dirs": total_dirs,
    }


def _build_tree(
    path: Path,
    prefix: str = "",
    max_depth: int = 10,
    current_depth: int = 0,
    include_hidden: bool = False,
) -> str:
    """Build a text representation of the directory tree."""
    if current_depth >= max_depth:
        return ""
    
    tree_str = ""
    try:
        items = sorted(path.iterdir())
        if not include_hidden:
            items = [f for f in items if not f.name.startswith(".")]
        
        for i, item in enumerate(items):
            is_last = i == len(items) - 1
            current_prefix = "└── " if is_last else "├── "
            tree_str += f"{prefix}{current_prefix}{item.name}\n"
            
            if item.is_dir():
                next_prefix = prefix + ("    " if is_last else "│   ")
                tree_str += _build_tree(
                    item,
                    next_prefix,
                    max_depth,
                    current_depth + 1,
                    include_hidden
                )
    except Exception:
        pass
    
    return tree_str


def _count_files_by_extension(path: Path, include_hidden: bool = False) -> Dict[str, int]:
    """Count files by extension."""
    counts = {}
    try:
        for file in path.rglob("*"):
            if not file.is_file():
                continue
            if not include_hidden and any(part.startswith(".") for part in file.parts):
                continue
            
            ext = file.suffix or "[no extension]"
            counts[ext] = counts.get(ext, 0) + 1
    except Exception:
        pass
    
    return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))


def _find_key_files(path: Path) -> Dict[str, Optional[str]]:
    """Find important files in the repository."""
    key_file_names = [
        "SPEC.md",
        "SPEC_V02_UPGRADE.md",
        "CONSTITUTION.md",
        "AGENT_CONTRACT.md",
        "README.md",
        "pyproject.toml",
        "requirements.txt",
        "adk.json",
    ]
    
    key_files = {}
    for key_file in key_file_names:
        # Search for the file
        matches = list(path.rglob(key_file))
        if matches:
            key_files[key_file] = str(matches[0].relative_to(path))
        else:
            key_files[key_file] = None
    
    return key_files


def _find_python_modules(path: Path) -> List[str]:
    """Find all Python modules in the repository."""
    modules = []
    try:
        for py_file in path.rglob("*.py"):
            if py_file.name.startswith("_"):
                continue
            if any(part.startswith(".") for part in py_file.parts):
                continue
            modules.append(str(py_file.relative_to(path)))
    except Exception:
        pass
    
    return sorted(modules)


@tool
def scan_specific_directory(
    repository_path: str,
    target_directory: str,
) -> Dict[str, Any]:
    """
    Scan a specific subdirectory within a repository.
    
    Args:
        repository_path: Path to the repository root
        target_directory: Relative path to the subdirectory to scan
    
    Returns:
        Dictionary with files and structure of the target directory
    """
    repo_path = Path(repository_path)
    target_path = repo_path / target_directory
    
    if not target_path.exists():
        return {
            "error": f"Directory not found: {target_directory}",
            "success": False,
        }
    
    files = []
    try:
        for file in sorted(target_path.rglob("*")):
            if file.is_file():
                files.append(str(file.relative_to(repo_path)))
    except Exception:
        pass
    
    return {
        "success": True,
        "directory": target_directory,
        "files": files,
        "file_count": len(files),
    }
