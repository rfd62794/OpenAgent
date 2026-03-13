"""
PythonProjectAnalyzer: Scans and maps Python projects.

Enables code-aware planning by building import graphs, identifying patterns,
and finding insertion points.
"""

import ast
import os
from pathlib import Path
from typing import Dict, List, Optional, Set
from collections import defaultdict

# Use relative imports within the package context if needed, 
# but for standalone analysis we can use absolute from src
from openagent.src.models.code_analysis import (
    FileInfo, ClassInfo, MethodInfo, AttributeInfo, FunctionInfo,
    DirInfo, CodebaseMap, ImportGraph, ImportEdge, InsertionPoint
)


class PythonProjectAnalyzer:
    """Analyzes Python projects to enable code-aware planning"""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.codebase_map: Optional[CodebaseMap] = None
    
    def analyze(self, verbose: bool = False) -> CodebaseMap:
        """
        Full codebase analysis.
        
        Returns:
            CodebaseMap with complete analysis
        """
        if verbose:
            print(f"Analyzing {self.repo_path}...")
        
        files = {}
        directories = {}
        imports = defaultdict(list)
        import_edges = []
        
        pydantic_models = []
        agents = []
        tests = []
        tools = []
        
        total_loc = 0
        
        # Scan all Python files
        for py_file in self.repo_path.rglob("*.py"):
            # Skip virtual environments and common ignore patterns
            if any(part.startswith('.') or part == "__pycache__" or part == "node_modules" or part == ".venv" or part == "venv" for part in py_file.parts):
                continue
            
            try:
                file_info = self._analyze_file(py_file)
                relative_path = os.path.relpath(str(py_file), str(self.repo_path))
                # Normalize to forward slashes for cross-platform consistency in the map
                relative_path = relative_path.replace("\\", "/")
                
                files[relative_path] = file_info
                total_loc += file_info.lines_of_code
                
                # Track patterns
                if file_info.is_pydantic_model:
                    pydantic_models.extend([
                        f"{relative_path}:{cls.name}"
                        for cls in file_info.classes
                        if cls.is_pydantic
                    ])
                
                if file_info.is_agent:
                    agents.extend([
                        f"{relative_path}:{cls.name}"
                        for cls in file_info.classes
                        if "Agent" in cls.name
                    ])
                
                if file_info.is_test:
                    tests.append(relative_path)
                
                if file_info.is_tool:
                    tools.append(relative_path)
                
                # Track imports
                imports[relative_path] = file_info.imports
                
                if verbose:
                    print(f"  ✓ {relative_path}")
            
            except Exception as e:
                if verbose:
                    import traceback
                    print(f"  ✗ {py_file}: {str(e)}")
                    # traceback.print_exc()
        
        # Build import graph
        all_resolved_paths = {f.replace("\\", "/"): f for f in files}
        
        for from_file, import_list in imports.items():
            for imp in import_list:
                # Try to resolve import to file
                to_file = self._resolve_import(from_file, imp)
                if to_file:
                    to_file = to_file.replace("\\", "/")
                    import_edges.append(
                        ImportEdge(
                            from_file=from_file,
                            to_file=to_file,
                            import_name=imp,
                            line_number=0
                        )
                    )
        
        import_graph = ImportGraph(edges=import_edges)
        
        # Detect circular dependencies
        circular_deps = import_graph.find_circular_deps()
        
        # Create codebase map
        self.codebase_map = CodebaseMap(
            repository_path=str(self.repo_path),
            files=files,
            directories=directories, # Could populate if needed
            imports=dict(imports),
            import_graph=import_graph,
            pydantic_models=pydantic_models,
            agents=agents,
            tests=tests,
            tools=tools,
            total_lines_of_code=total_loc,
            modules=len(files),
            circular_dependencies=circular_deps,
        )
        
        if verbose:
            print(f"\nAnalysis complete:")
            print(f"  Files: {len(files)}")
            print(f"  LOC: {total_loc}")
            print(f"  Pydantic models: {len(pydantic_models)}")
            print(f"  Agents: {len(agents)}")
            print(f"  Circular deps: {len(circular_deps)}")
        
        return self.codebase_map
    
    def _analyze_file(self, file_path: Path) -> FileInfo:
        """Analyze a single Python file"""
        
        source = file_path.read_text(encoding="utf-8", errors="replace")
        lines = source.split('\n')
        
        relative_path = str(file_path.relative_to(self.repo_path)).replace("\\", "/")
        
        try:
            tree = ast.parse(source)
        except SyntaxError:
            # If parsing fails, return minimal info
            return FileInfo(
                path=str(file_path),
                relative_path=relative_path,
                size_bytes=len(source),
                lines_of_code=len(lines),
            )
        
        # Extract imports
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(node.module)
                # Handle relative imports if needed by looking at node.level
        
        # Extract classes
        classes = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                class_info = self._extract_class_info(node)
                classes.append(class_info)
        
        # Extract functions
        functions = []
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_info = FunctionInfo(
                    name=node.name,
                    line_number=node.lineno,
                    docstring=ast.get_docstring(node),
                    parameters=[arg.arg for arg in node.args.args],
                    decorators=[self._get_decorator_name(d) for d in node.decorator_list],
                )
                functions.append(func_info)
        
        # Detect patterns
        is_pydantic = any(cls.is_pydantic for cls in classes)
        is_agent = any("Agent" in cls.name for cls in classes)
        is_test = "test" in file_path.name.lower()
        is_tool = any("tool" in cls.name.lower() for cls in classes)
        
        return FileInfo(
            path=str(file_path),
            relative_path=relative_path,
            size_bytes=len(source),
            lines_of_code=len(lines),
            docstring=ast.get_docstring(tree),
            imports=list(set(imports)),
            classes=classes,
            functions=functions,
            is_pydantic_model=is_pydantic,
            is_agent=is_agent,
            is_test=is_test,
            is_tool=is_tool,
            pattern_matches=[p for p in ["pydantic", "agent", "test", "tool"]
                           if locals()[f"is_{p}"]],
        )
    
    def _extract_class_info(self, node: ast.ClassDef) -> ClassInfo:
        """Extract information from a class definition"""
        
        # Extract methods
        methods = []
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                methods.append(MethodInfo(
                    name=item.name,
                    line_number=item.lineno,
                    docstring=ast.get_docstring(item),
                    parameters=[arg.arg for arg in item.args.args],
                    decorators=[self._get_decorator_name(d) for d in item.decorator_list],
                    body_lines=item.end_lineno - item.lineno if hasattr(item, 'end_lineno') else 0
                ))
        
        # Extract attributes
        attributes = []
        for item in node.body:
            if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                attributes.append(AttributeInfo(
                    name=item.target.id,
                    line_number=item.lineno,
                ))
            elif isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                         attributes.append(AttributeInfo(
                            name=target.id,
                            line_number=item.lineno,
                        ))
        
        # Detect patterns
        base_classes = [self._get_name(base) for base in node.bases]
        is_pydantic = any("BaseModel" in base or "BaseAgent" in base for base in base_classes)
        is_dataclass = any(self._get_decorator_name(dec) == "dataclass" for dec in node.decorator_list)
        is_abstract = any("ABC" in base for base in base_classes)
        
        return ClassInfo(
            name=node.name,
            line_number=node.lineno,
            docstring=ast.get_docstring(node),
            base_classes=base_classes,
            methods=methods,
            attributes=attributes,
            decorators=[self._get_decorator_name(dec) for dec in node.decorator_list],
            is_pydantic=is_pydantic,
            is_dataclass=is_dataclass,
            is_abstract=is_abstract,
            closing_line=node.end_lineno or node.lineno,
        )

    def _get_name(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        return str(node)

    def _get_decorator_name(self, node: ast.AST) -> str:
        if isinstance(node, ast.Call):
            return self._get_name(node.func)
        return self._get_name(node)
    
    def _resolve_import(self, from_file: str, import_name: str) -> Optional[str]:
        """Try to resolve an import to a file path"""
        parts = import_name.split('.')
        
        # Possible locations to check
        candidates = []
        
        # 1. Direct path from repo root
        candidates.append(Path(*parts).with_suffix(".py"))
        candidates.append(Path(*parts) / "__init__.py")
        
        # 2. Package relative (simplified)
        # In OpenAgent, many imports start with 'openagent.'
        if parts[0] == "openagent":
             candidates.append(Path(*parts).with_suffix(".py"))
             candidates.append(Path(*parts) / "__init__.py")
        
        for cand in candidates:
            abs_cand = self.repo_path / cand
            if abs_cand.exists() and abs_cand.is_file():
                return str(cand).replace("\\", "/")
        
        return None
    
    def find_insertion_points(
        self,
        target_file: str,
        insertion_type: str = "end_of_file"
    ) -> List[InsertionPoint]:
        """
        Find valid locations to insert new code.
        """
        if not self.codebase_map or target_file not in self.codebase_map.files:
            return []
        
        file_info = self.codebase_map.files[target_file]
        points = []
        
        if insertion_type == "end_of_file":
            points.append(InsertionPoint(
                file_path=target_file,
                line_number=file_info.lines_of_code + 1,
                context="end_of_file",
                indentation_level=0
            ))
        
        elif insertion_type == "after_imports":
            # Logic to find last import line from AST could go here
            points.append(InsertionPoint(
                file_path=target_file,
                line_number=len(file_info.imports) + 2 if file_info.imports else 1,
                context="after_imports",
                indentation_level=0
            ))
        
        return points
    
    def get_similar_code(
        self,
        pattern_type: str,
        keywords: List[str]
    ) -> List[str]:
        """Find existing code matching pattern"""
        if not self.codebase_map:
            return []
            
        results = []
        
        if pattern_type == "pydantic_model":
            for model in self.codebase_map.pydantic_models:
                if any(kw.lower() in model.lower() for kw in keywords):
                    results.append(model)
        
        elif pattern_type == "agent":
            for agent in self.codebase_map.agents:
                if any(kw.lower() in agent.lower() for kw in keywords):
                    results.append(agent)
        
        elif pattern_type == "test":
            for test in self.codebase_map.tests:
                if any(kw.lower() in test.lower() for kw in keywords):
                    results.append(test)
        
        return results[:3]  # Return top 3 matches
