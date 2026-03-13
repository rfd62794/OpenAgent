"""
DocReader Tool: Read and parse documentation files.

Wrapped from v0.1 doc_reader.py for ADK compatibility.
"""

from pathlib import Path
from typing import Optional, Dict, Any, List
from google.adk import tool


@tool
def read_document(
    repository_path: str,
    document_name: str,
) -> Dict[str, Any]:
    """
    Read a document from the repository.
    
    Common documents:
    - "SPEC.md" (feature specification)
    - "CONSTITUTION.md" (governance principles)
    - "AGENT_CONTRACT.md" (project contract)
    - "README.md" (overview)
    - "docs/state/current.md" (current progress)
    
    Args:
        repository_path: Path to the repository root
        document_name: Name of the document to read
    
    Returns:
        Dictionary containing content and metadata
    """
    repo_path = Path(repository_path)
    
    # Try multiple possible locations
    possible_paths = [
        repo_path / document_name,
        repo_path / "docs" / document_name,
        repo_path / "docs" / "state" / document_name,
        repo_path / "openagent" / document_name,
    ]
    
    for doc_path in possible_paths:
        if doc_path.exists() and doc_path.is_file():
            try:
                content = doc_path.read_text(encoding="utf-8")
                return {
                    "success": True,
                    "exists": True,
                    "path": str(doc_path.relative_to(repo_path)),
                    "content": content,
                    "size": len(content),
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": f"Error reading file: {str(e)}",
                }
    
    # File not found in any location
    return {
        "success": False,
        "exists": False,
        "document_name": document_name,
        "error": f"Document not found: {document_name}",
        "searched_paths": [str(p) for p in possible_paths],
    }


@tool
def read_multiple_documents(
    repository_path: str,
    document_names: List[str],
) -> Dict[str, Any]:
    """
    Read multiple documents from the repository at once.
    
    Args:
        repository_path: Path to the repository root
        document_names: List of document names to read
    
    Returns:
        Dictionary with results for each document
    """
    documents = {}
    for doc_name in document_names:
        result = read_document(repository_path, doc_name)
        documents[doc_name] = result
    
    return {
        "success": True,
        "documents": documents,
        "total_read": sum(1 for r in documents.values() if r.get("exists")),
    }


@tool
def parse_spec_md(
    repository_path: str,
) -> Dict[str, Any]:
    """
    Read and parse SPEC.md, extracting key sections.
    
    Args:
        repository_path: Path to the repository root
    
    Returns:
        Dictionary with parsed sections
    """
    spec_result = read_document(repository_path, "SPEC.md")
    if not spec_result.get("exists"):
        spec_result = read_document(repository_path, "SPEC_V02_UPGRADE.md")
    
    if not spec_result.get("exists"):
        return {
            "success": False,
            "error": "Specification document not found",
        }
    
    content = spec_result["content"]
    
    # Extract sections (simple heading-based parsing)
    sections = {}
    current_section = None
    current_content = []
    
    for line in content.split("\n"):
        if line.startswith("# ") or line.startswith("## "):
            if current_section:
                sections[current_section] = "\n".join(current_content).strip()
            current_section = line.lstrip("# ").strip()
            current_content = []
        else:
            if current_section:
                current_content.append(line)
    
    if current_section:
        sections[current_section] = "\n".join(current_content).strip()
    
    return {
        "success": True,
        "sections": sections,
        "section_count": len(sections),
    }
