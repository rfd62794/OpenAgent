"""
Pydantic models for Python project analysis and code elaboration.

Enables code-aware task decomposition with file:line references.
"""

from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
from pydantic import BaseModel, Field
from datetime import datetime, timezone


# ============================================================================
# ANALYSIS MODELS
# ============================================================================

class MethodInfo(BaseModel):
    """Information about a method"""
    name: str
    line_number: int
    docstring: Optional[str] = None
    parameters: List[str] = Field(default_factory=list)
    return_type: Optional[str] = None
    decorators: List[str] = Field(default_factory=list)
    body_lines: int = 0


class AttributeInfo(BaseModel):
    """Information about a class attribute"""
    name: str
    line_number: int
    type_hint: Optional[str] = None
    default_value: Optional[str] = None


class ClassInfo(BaseModel):
    """Information about a class definition"""
    name: str
    line_number: int
    docstring: Optional[str] = None
    base_classes: List[str] = Field(default_factory=list)
    methods: List[MethodInfo] = Field(default_factory=list)
    attributes: List[AttributeInfo] = Field(default_factory=list)
    decorators: List[str] = Field(default_factory=list)
    is_abstract: bool = False
    is_dataclass: bool = False
    is_pydantic: bool = False
    closing_line: int = 0  # Where class ends


class FunctionInfo(BaseModel):
    """Information about a module-level function"""
    name: str
    line_number: int
    docstring: Optional[str] = None
    parameters: List[str] = Field(default_factory=list)
    return_type: Optional[str] = None
    decorators: List[str] = Field(default_factory=list)


class FileInfo(BaseModel):
    """Information about a single Python file"""
    path: str
    relative_path: str
    size_bytes: int = 0
    lines_of_code: int = 0
    docstring: Optional[str] = None
    imports: List[str] = Field(default_factory=list)
    classes: List[ClassInfo] = Field(default_factory=list)
    functions: List[FunctionInfo] = Field(default_factory=list)
    
    # Pattern matching
    is_pydantic_model: bool = False
    is_agent: bool = False
    is_test: bool = False
    is_tool: bool = False
    pattern_matches: List[str] = Field(default_factory=list)


class DirInfo(BaseModel):
    """Information about a directory"""
    path: str
    relative_path: str
    files: List[str] = Field(default_factory=list)
    subdirs: List[str] = Field(default_factory=list)


class ImportEdge(BaseModel):
    """Single import dependency"""
    from_file: str
    to_file: str
    import_name: str
    line_number: int


class ImportGraph(BaseModel):
    """Complete import dependency graph"""
    edges: List[ImportEdge] = Field(default_factory=list)
    
    def get_dependents(self, module: str) -> List[str]:
        """What imports this module?"""
        return list(set(
            edge.from_file for edge in self.edges
            if edge.to_file == module
        ))
    
    def get_dependencies(self, module: str) -> List[str]:
        """What does this module import?"""
        return list(set(
            edge.to_file for edge in self.edges
            if edge.from_file == module
        ))
    
    def find_circular_deps(self) -> List[Tuple[str, str]]:
        """Detect circular imports"""
        cycles = []
        visited = set()
        rec_stack = set()
        
        def visit(node):
            if node in rec_stack:
                cycles.append((node, node)) # Simplified
                return
            if node in visited:
                return
                
            visited.add(node)
            rec_stack.add(node)
            
            for dep in self.get_dependencies(node):
                if dep in rec_stack:
                    cycles.append((node, dep))
                else:
                    visit(dep)
            
            rec_stack.remove(node)
        
        all_nodes = set()
        for edge in self.edges:
            all_nodes.add(edge.from_file)
            all_nodes.add(edge.to_file)
            
        for node in all_nodes:
            if node not in visited:
                visit(node)
        
        return cycles


class CodebaseMap(BaseModel):
    """Complete map of a Python codebase"""
    repository_path: str
    python_version: str = "3.12"
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Structure
    files: Dict[str, FileInfo] = Field(default_factory=dict)
    directories: Dict[str, DirInfo] = Field(default_factory=dict)
    
    # Dependencies
    imports: Dict[str, List[str]] = Field(default_factory=dict)
    import_graph: ImportGraph = Field(default_factory=ImportGraph)
    
    # Patterns
    pydantic_models: List[str] = Field(default_factory=list)
    agents: List[str] = Field(default_factory=list)
    tests: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    
    # Metadata
    total_lines_of_code: int = 0
    modules: int = 0
    circular_dependencies: List[Tuple[str, str]] = Field(default_factory=list)
    unused_imports: List[Tuple[str, str]] = Field(default_factory=list)


# ============================================================================
# INSERTION POINT MODELS
# ============================================================================

class InsertionPoint(BaseModel):
    """Where to insert new code"""
    file_path: str
    line_number: int
    context: str  # "end_of_file" | "after_imports" | "in_class" | "after_class"
    before_code: Optional[str] = None
    after_code: Optional[str] = None
    required_imports: List[str] = Field(default_factory=list)
    indentation_level: int = 0
    validation_method: str = "ast_insertion"  # "ast_insertion" | "regex_safe" | "manual_review"


class InsertionValidation(BaseModel):
    """Result of validating a code insertion"""
    is_valid: bool
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    indentation_correct: bool = True
    no_syntax_errors: bool = True
    no_import_conflicts: bool = True


# ============================================================================
# ELABORATION MODELS
# ============================================================================

class Step(BaseModel):
    """Single executable step within a task"""
    step_id: str
    sequence: int
    title: str
    description: str
    action_type: str  # "create_file" | "add_code" | "modify_code" | "run_command" | "review"
    
    # Location
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    
    # Code context
    before_code: Optional[str] = None
    code_to_insert: Optional[str] = None
    after_code: Optional[str] = None
    
    # Pattern reference
    pattern_source: Optional[str] = None  # "src/models/assessment_result.py:line 15"
    
    # Effort
    estimated_minutes: int
    
    # Validation
    success_criteria: List[str] = Field(default_factory=list)
    validation_method: str  # "ast_check" | "import_test" | "pytest" | "manual"
    
    # Rollback
    rollback_action: Optional[str] = None


class StepSkeleton(BaseModel):
    """Outline of a step (Pass 1 of surgical elaboration)"""
    step_id: str
    sequence: int
    title: str
    description: str
    action_type: str  # "create_file" | "add_code" | "modify_code" | "run_command" | "review"
    
    # Location (if relevant)
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    
    # Pattern hint
    pattern_type: Optional[str] = None  # "pydantic_model" | "agent" | "test" | etc.


class StepDetail(BaseModel):
    """Complete details for a step (Pass 2 of surgical elaboration)"""
    step_id: str
    
    # Code
    code_to_insert: Optional[str] = None
    before_code: Optional[str] = None
    after_code: Optional[str] = None
    
    # Validation
    success_criteria: List[str] = Field(default_factory=list)
    validation_method: str = "ast_check"  # "ast_check" | "import_test" | "pytest" | "manual"
    
    # References
    pattern_source: Optional[str] = None
    
    # Timing
    estimated_minutes: int = 15
    
    # Rollback
    rollback_action: Optional[str] = None


class CodeSnippet(BaseModel):
    """Actual code to insert"""
    id: str
    language: str = "python"
    code: str
    source_file: Optional[str] = None
    source_line: Optional[int] = None
    usage: str = ""
    indentation: int = 0
    placeholders: Dict[str, str] = Field(default_factory=dict)


class FileChange(BaseModel):
    """Summary of changes to a file"""
    file: str
    operation: str  # "create" | "modify" | "delete"
    lines_added: int = 0
    lines_removed: int = 0


class ElaboratedTask(BaseModel):
    """Task with concrete, executable steps"""
    task_id: str
    title: str
    original_task: dict  # Serialized Task
    
    # Elaboration
    steps: List[Step] = Field(default_factory=list)
    code_snippets: List[CodeSnippet] = Field(default_factory=list)
    required_imports: List[str] = Field(default_factory=list)
    file_changes: List[FileChange] = Field(default_factory=list)
    
    # Refined estimates
    refined_effort_minutes: int
    refined_risk_level: str  # "low" | "medium" | "high"
    
    # Blockers
    blockers: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    
    # Execution
    execution_order: List[int] = Field(default_factory=list)
    rollback_steps: List[Step] = Field(default_factory=list)


class ExecutableRoadmap(BaseModel):
    """Complete, executable roadmap"""
    roadmap: dict  # Serialized Roadmap
    codebase_map: CodebaseMap
    elaborated_tasks: List[ElaboratedTask] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Execution guide
    execution_order: List[str] = Field(default_factory=list)
    parallel_tasks: List[List[str]] = Field(default_factory=list)
    
    # Summary
    summary: dict = Field(default_factory=dict)
