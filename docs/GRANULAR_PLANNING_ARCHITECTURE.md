# Granular Planning Architecture
## Code-Aware, Multi-Pass Task Decomposition

**Version**: 1.0  
**Date**: March 12, 2026  
**Status**: Architecture Phase  
**Purpose**: Enable OpenAgent to generate executable task specifications with file:line references and code snippets

---

## EXECUTIVE SUMMARY

The **Granular Planning Layer** transforms abstract tasks into concrete, file-aware specifications that can be executed by CoderAgent or developers.

### Problem
- Tasks are still too high-level: "Implement ConsensusProtocol Model"
- No reference to where in codebase to make changes
- No concrete steps or code snippets
- Effort estimates are rough (2-4 hours) without understanding actual scope

### Solution
A **multi-pass system** that:
1. **Pass 1**: Generate Goals → Phases → Milestones → Tasks (DesignerAgent - DONE)
2. **Pass 2**: Analyze codebase structure and patterns (PythonProjectAnalyzer - NEW)
3. **Pass 3**: Elaborate tasks into steps with file:line references (TaskElaboratorAgent - NEW)
4. **Pass 4**: Verify feasibility and refine effort estimates (VerificationAgent - EXISTING)

---

## PART 1: PYTHON PROJECT ANALYZER

### 1.1 Purpose
Scan and map a Python project to understand:
- File structure and organization
- Import dependencies (who imports what)
- Class hierarchies and inheritance
- Existing code patterns (Pydantic models, decorators, test patterns)
- Where to insert new code

### 1.2 Core Data Models

#### CodebaseMap
```python
class CodebaseMap:
  """Complete map of a Python codebase"""
  
  repository_path: str
  python_version: str
  
  # Structure
  files: Dict[str, FileInfo]          # path → metadata
  directories: Dict[str, DirInfo]     # path → contents
  
  # Dependencies
  imports: Dict[str, List[str]]       # "src/agents/auditor.py" → ["src/models/assessment.py", ...]
  import_graph: ImportGraph           # Full dependency graph
  
  # Patterns
  pydantic_models: List[PydanticInfo] # All Pydantic BaseModel classes
  agents: List[AgentInfo]             # All BaseAgent subclasses
  tests: List[TestInfo]               # All test files
  
  # Metadata
  generated_at: datetime
  total_lines_of_code: int
  modules: int
  
  # Analysis
  circular_dependencies: List[Tuple[str, str]]
  unused_imports: List[Tuple[str, str]]
```

#### FileInfo
```python
class FileInfo:
  """Information about a single Python file"""
  
  path: str
  relative_path: str
  size_bytes: int
  lines_of_code: int
  
  # Content
  docstring: Optional[str]
  imports: List[str]
  
  # Definitions in file
  classes: List[ClassInfo]
  functions: List[FunctionInfo]
  
  # Pattern matching
  is_pydantic_model: bool
  is_agent: bool
  is_test: bool
  is_tool: bool
  
  # Template suitability
  pattern_matches: List[str]  # ["pydantic_model", "factory_function", ...]
```

#### ClassInfo
```python
class ClassInfo:
  """Information about a class definition"""
  
  name: str
  line_number: int
  docstring: Optional[str]
  
  # Structure
  base_classes: List[str]
  methods: List[MethodInfo]
  attributes: List[AttributeInfo]
  
  # Type info
  decorators: List[str]
  is_abstract: bool
  is_dataclass: bool
  is_pydantic: bool
  
  # For insertion
  closing_line: int  # Where class ends
```

#### MethodInfo
```python
class MethodInfo:
  """Information about a method"""
  
  name: str
  line_number: int
  docstring: Optional[str]
  
  # Signature
  parameters: List[str]
  return_type: Optional[str]
  
  # Content
  decorators: List[str]
  body_lines: int
```

#### InsertionPoint
```python
class InsertionPoint:
  """Where to insert new code"""
  
  file_path: str
  line_number: int
  context: str  # "end_of_file" | "after_imports" | "in_class" | "after_class"
  
  # What to insert before/after
  before_code: Optional[str]  # Code snippet before insertion
  after_code: Optional[str]   # Code snippet after insertion
  
  # Required context
  required_imports: List[str]
  indentation_level: int
  
  # Safety
  validation_method: str  # "ast_insertion" | "regex_safe" | "manual_review"
```

#### ImportGraph
```python
class ImportGraph:
  """Full import dependency graph"""
  
  edges: Dict[str, List[str]]  # from → [to, to, ...]
  
  def get_dependents(module: str) -> List[str]:
    """What imports this module?"""
    
  def get_dependencies(module: str) -> List[str]:
    """What does this module import?"""
    
  def find_circular_deps() -> List[Cycle]:
    """Detect circular imports"""
    
  def get_import_path(from_module: str, to_module: str) -> List[str]:
    """Shortest path from one module to another"""
```

#### PatternLibrary
```python
class PatternLibrary:
  """Collection of existing code patterns"""
  
  pydantic_models: Dict[str, str]     # name → code snippet
  base_agents: Dict[str, str]         # name → code snippet
  test_templates: Dict[str, str]      # name → code snippet
  
  def find_similar(pattern_type: str, keywords: List[str]) -> List[Tuple[str, str]]:
    """Find similar patterns in codebase"""
    # Search for Pydantic models with "consensus" in name
    # Return: [(class_name, file_path), ...]
    
  def get_template(class_name: str) -> str:
    """Get full source code of a class as template"""
```

### 1.3 PythonProjectAnalyzer Implementation

```python
class PythonProjectAnalyzer:
  """Analyzes Python projects to enable code-aware planning"""
  
  def __init__(self, repo_path: str):
    self.repo_path = Path(repo_path)
    self.codebase_map: Optional[CodebaseMap] = None
    
  def analyze(self) -> CodebaseMap:
    """
    Full codebase analysis in one call.
    
    Steps:
    1. Scan all .py files
    2. Parse each file with AST
    3. Extract classes, functions, imports
    4. Build import graph
    5. Identify patterns
    6. Detect issues (circular deps, etc.)
    
    Returns:
      CodebaseMap with complete analysis
    """
    
  def get_file_info(file_path: str) -> FileInfo:
    """Get metadata for a single file"""
    
  def get_class_info(file_path: str, class_name: str) -> ClassInfo:
    """Get metadata for a specific class"""
    
  def find_insertion_points(
    target_file: str,
    insertion_type: str  # "end_of_file" | "after_imports" | "in_class"
  ) -> List[InsertionPoint]:
    """
    Find valid locations to insert new code.
    
    Examples:
    - "Add method to class X" → InsertionPoint before closing brace
    - "Add import" → InsertionPoint after existing imports
    - "Add new function" → InsertionPoint end of file
    """
    
  def get_similar_code(
    pattern_type: str,  # "pydantic_model" | "agent" | "test"
    keywords: List[str]
  ) -> List[CodeTemplate]:
    """
    Find existing code matching pattern.
    
    Usage:
    - Task: "Create ConsensusProtocol model"
    - Call: get_similar_code("pydantic_model", ["consensus"])
    - Returns: [AssessmentResult from models/assessment_result.py, ...]
    """
    
  def analyze_imports(file_path: str) -> ImportAnalysis:
    """
    What does this file need to import?
    
    Returns:
    - Required imports
    - Where they should go
    - Any circular dependency risks
    """
    
  def get_test_pattern(tested_module: str) -> Optional[str]:
    """
    Get test pattern for a module.
    
    Returns existing test file structure
    """
    
  def validate_insertion(
    file_path: str,
    line_number: int,
    code_to_insert: str
  ) -> InsertionValidation:
    """
    Check if insertion is safe.
    
    Validates:
    - No syntax errors
    - No import conflicts
    - Proper indentation
    - No overwriting existing code
    """
    
  def build_dependency_map(files_to_modify: List[str]) -> DependencyMap:
    """
    What else might break if we modify these files?
    
    Returns:
    - Which files import from files_to_modify
    - What exports they depend on
    - Ripple effect analysis
    """
```

---

## PART 2: TASK ELABORATOR AGENT

### 2.1 Purpose
Convert abstract tasks into concrete steps with file:line references.

### 2.2 Input/Output

#### Input: Task + CodebaseMap
```python
task = Task(
  task_id="task_001_001_001",
  title="Create ConsensusProtocol Pydantic Model",
  milestone_id="ms_001_001",
  description="Implement consensus protocol data structures",
  file_paths=["src/models/consensus.py"],  # Hint from DesignerAgent
  effort_estimate={"likely_minutes": 60}
)

codebase_map = analyzer.analyze()
```

#### Output: ElaboratedTask
```python
class ElaboratedTask:
  """Task with concrete, executable steps"""
  
  task_id: str
  title: str
  
  # Original
  original_task: Task
  
  # Elaboration
  steps: List[Step]
  code_snippets: List[CodeSnippet]
  required_imports: List[str]
  file_changes: List[FileChange]
  
  # Refined estimates
  refined_effort_minutes: int  # More accurate after analysis
  refined_risk_level: str  # "low" | "medium" | "high"
  
  # Blockers
  blockers: List[str]
  dependencies: List[str]
  
  # Execution guide
  execution_order: List[int]  # Order to execute steps
  rollback_steps: List[Step]  # How to undo this task
```

#### Step
```python
class Step:
  """Single executable step within a task"""
  
  step_id: str
  sequence: int
  
  # What to do
  title: str
  description: str
  action_type: str  # "create_file" | "add_code" | "modify_code" | "run_command" | "review"
  
  # Where
  file_path: Optional[str]
  line_number: Optional[int]  # Line to insert at
  
  # Code context
  before_code: Optional[str]     # What's there now
  code_to_insert: Optional[str]  # What to add
  after_code: Optional[str]      # What comes after
  
  # Pattern reference
  pattern_source: Optional[str]  # "src/models/assessment_result.py:line 15"
  
  # Effort
  estimated_minutes: int
  
  # Validation
  success_criteria: List[str]
  validation_method: str  # "ast_check" | "import_test" | "pytest" | "manual"
  
  # Rollback
  rollback_action: Optional[str]  # How to undo
```

#### CodeSnippet
```python
class CodeSnippet:
  """Actual code to insert"""
  
  id: str
  language: str  # "python"
  code: str
  
  # Context
  source_file: Optional[str]  # Where this pattern came from
  source_line: Optional[int]
  
  # Instructions
  usage: str  # "Insert at line 25 after imports"
  indentation: int
  
  # Variables to substitute
  placeholders: Dict[str, str]  # {"MODEL_NAME": "ConsensusProtocol"}
```

### 2.3 TaskElaboratorAgent Implementation

```python
class TaskElaboratorAgent(BaseAgent):
  """
  Converts abstract tasks into concrete, executable steps.
  """
  
  ELABORATOR_SYSTEM_PROMPT = """
  You are an expert code elaborator specializing in Python projects.
  
  Given a task and a codebase map, you will:
  1. Identify exact files that need modification
  2. Find insertion points (line numbers)
  3. Reference similar code patterns
  4. Generate concrete steps with file:line references
  5. Estimate effort accurately
  6. Identify blockers and risks
  
  Output ONLY valid JSON matching ElaboratedTask schema.
  """
  
  def __init__(
    self,
    llm_adapter: Optional[OpenRouterLLMAdapter] = None,
    model: str = "deepseek/deepseek-chat",
  ):
    super().__init__(
      name="elaborator",
      description="Converts tasks into executable steps with file references",
      system_prompt=self.ELABORATOR_SYSTEM_PROMPT,
      llm_adapter=llm_adapter,
      model=model,
    )
  
  def elaborate_task(
    self,
    task: Task,
    codebase_map: CodebaseMap,
  ) -> ElaboratedTask:
    """
    Elaborate a task into concrete steps.
    
    Args:
      task: Abstract task from DesignerAgent
      codebase_map: Project analysis from PythonProjectAnalyzer
    
    Returns:
      ElaboratedTask with file:line references and steps
    """
    
    # Build elaboration prompt
    prompt = self._build_elaboration_prompt(task, codebase_map)
    
    # Call LLM
    llm_response = self._generate(
      prompt=prompt,
      temperature=0.3,  # Deterministic for code
      max_tokens=4096,
    )
    
    # Parse response
    elaborated = self._parse_elaborated_task(
      llm_response=llm_response,
      task=task,
    )
    
    return elaborated
  
  def _build_elaboration_prompt(
    self,
    task: Task,
    codebase_map: CodebaseMap,
  ) -> str:
    """Build the elaboration prompt"""
    
    # Find relevant patterns
    similar_patterns = codebase_map.pattern_library.find_similar(
      pattern_type=self._infer_pattern_type(task),
      keywords=self._extract_keywords(task.title)
    )
    
    prompt = f"""
Task Elaboration Request

Task: {task.title}
Description: {task.description}
Files: {task.file_paths}
Effort Estimate: {task.effort_estimate['likely_minutes']} minutes

Codebase Context:
- Total Python files: {len(codebase_map.files)}
- Existing Pydantic models: {len(codebase_map.pydantic_models)}
- Test patterns: {len(codebase_map.tests)}

Similar Patterns (use as templates):
{self._format_patterns(similar_patterns)}

File Structure:
{self._format_file_structure(codebase_map, task.file_paths)}

Instructions:
1. Identify exact files to create/modify
2. For each file:
   - Specify line number for insertions
   - Reference pattern source
   - Generate code snippet
3. Break into 4-6 concrete steps
4. Each step has:
   - file:line reference
   - Code to insert
   - Success criteria
   - Effort estimate
5. Identify blockers and dependencies

Return JSON matching ElaboratedTask schema.
"""
    return prompt
```

### 2.4 Elaboration Rules

For each task type:

**Code Tasks** (implement a class/function):
```
Step 1: Create file [path] (if new)
Step 2: Add imports [list] to [file:line]
Step 3: Define class [name] at [file:line]
Step 4: Implement method [name] at [file:line]
Step 5: Add to __init__.py [file:line]
Step 6: Verify with: python -c "from module import Class"
```

**Test Tasks** (write tests):
```
Step 1: Create tests/test_[module].py
Step 2: Import test utilities and target module
Step 3: Write test_[feature_1] at [line]
Step 4: Write test_[feature_2] at [line]
Step 5: Run: pytest tests/test_[module].py
```

**Design Tasks** (documentation):
```
Step 1: Create docs/[topic]/[name].md
Step 2: Add architecture diagram section
Step 3: Add examples section
Step 4: Validate markdown syntax
```

---

## PART 3: MULTI-PASS GRANULAR PLANNING ORCHESTRATOR

### 3.1 Pipeline

```
[Pass 1] DesignerAgent
  Input: AssessmentResult
  Output: Roadmap (Goals → Phases → Milestones → Tasks)
  Status: DONE ✅

[Pass 2] PythonProjectAnalyzer
  Input: Repository path
  Output: CodebaseMap (files, imports, patterns, insertion points)
  Status: TODO

[Pass 3] TaskElaboratorAgent (for each task in roadmap)
  Input: Task + CodebaseMap
  Output: ElaboratedTask (steps with file:line references)
  Status: TODO

[Pass 4] VerificationAgent (optional, for high-risk tasks)
  Input: ElaboratedTask
  Output: Feasibility assessment, effort refinement
  Status: EXISTING (can be reused)

[Output] ExecutableRoadmap
  Fully concrete, file-aware, executable specification
```

### 3.2 GranularPlanningOrchestrator Class

```python
class GranularPlanningOrchestrator:
  """
  Multi-pass orchestrator for granular planning.
  """
  
  def __init__(self):
    self.designer = self.agents["self_auditor"]  # Wait, need DesignerAgent
    self.analyzer = PythonProjectAnalyzer()
    self.elaborator = TaskElaboratorAgent()
    self.verifier = self.agents["verifier"]
  
  def generate_executable_roadmap(
    self,
    assessment: AssessmentResult,
    repository_path: str,
    verbose: bool = True,
  ) -> ExecutableRoadmap:
    """
    Generate fully granular, executable roadmap.
    
    Pass 1: Design (DesignerAgent)
    Pass 2: Analyze (PythonProjectAnalyzer)
    Pass 3: Elaborate (TaskElaboratorAgent)
    Pass 4: Verify (VerificationAgent, optional)
    """
    
    if verbose:
      print("\n[Pass 1/4] Designing roadmap structure...")
    
    # Pass 1: Get high-level roadmap
    roadmap = self.designer.design_roadmap(assessment)
    
    if verbose:
      print(f"  Generated {len(roadmap.goals)} goals, {len(roadmap.tasks)} tasks")
    
    if verbose:
      print("\n[Pass 2/4] Analyzing project structure...")
    
    # Pass 2: Analyze codebase
    codebase_map = self.analyzer.analyze(repository_path)
    
    if verbose:
      print(f"  Analyzed {len(codebase_map.files)} files")
      print(f"  Found {len(codebase_map.pydantic_models)} Pydantic models")
    
    if verbose:
      print("\n[Pass 3/4] Elaborating tasks into steps...")
    
    # Pass 3: Elaborate each task
    elaborated_tasks = []
    for task in roadmap.tasks:
      if verbose:
        print(f"  Elaborating: {task.title}")
      
      elaborated = self.elaborator.elaborate_task(task, codebase_map)
      elaborated_tasks.append(elaborated)
      
      if verbose:
        print(f"    → {len(elaborated.steps)} steps, {elaborated.refined_effort_minutes} min")
    
    # Pass 4 (optional): Verify high-risk tasks
    if verbose:
      print("\n[Pass 4/4] Verifying feasibility (high-risk tasks)...")
    
    for elaborated_task in elaborated_tasks:
      if elaborated_task.refined_risk_level == "high":
        verification = self.verifier.verify_elaboration(elaborated_task, codebase_map)
        if not verification["feasible"]:
          if verbose:
            print(f"  ⚠️  {elaborated_task.title}: {verification['reason']}")
    
    # Combine into executable roadmap
    executable_roadmap = ExecutableRoadmap(
      roadmap=roadmap,
      codebase_map=codebase_map,
      elaborated_tasks=elaborated_tasks,
      generated_at=datetime.utcnow(),
    )
    
    if verbose:
      print(f"\n✅ Executable roadmap generated")
      print(f"  Total tasks: {len(elaborated_tasks)}")
      print(f"  Total steps: {sum(len(t.steps) for t in elaborated_tasks)}")
      print(f"  Total effort: {sum(t.refined_effort_minutes for t in elaborated_tasks)} minutes")
    
    return executable_roadmap
  
  def save_executable_roadmap(
    self,
    executable_roadmap: ExecutableRoadmap,
    output_path: str,
  ):
    """Save to JSON for execution"""
    output_file = Path(output_path)
    output_file.write_text(
      json.dumps(executable_roadmap.dict(), indent=2, default=str)
    )
```

### 3.3 ExecutableRoadmap Output

```python
class ExecutableRoadmap:
  """Complete, executable roadmap"""
  
  # Original
  roadmap: Roadmap
  codebase_map: CodebaseMap
  
  # Elaborated
  elaborated_tasks: List[ElaboratedTask]
  
  # Metadata
  generated_at: datetime
  
  # Execution guide
  execution_order: List[str]  # task_ids in execution order
  parallel_tasks: List[List[str]]  # task_ids that can run in parallel
  
  # Summary
  summary: {
    "total_tasks": int,
    "total_steps": int,
    "total_effort_minutes": int,
    "files_to_create": List[str],
    "files_to_modify": List[str],
    "risk_assessment": Dict,
  }
```

---

## PART 4: OUTPUT EXAMPLE

For task: "Implement ConsensusProtocol Model"

```json
{
  "elaborated_task": {
    "task_id": "task_001_001_001",
    "title": "Implement ConsensusProtocol Pydantic Model",
    "refined_effort_minutes": 65,
    "refined_risk_level": "low",
    
    "steps": [
      {
        "step_id": "step_1",
        "sequence": 1,
        "title": "Create src/models/consensus.py",
        "action_type": "create_file",
        "file_path": "src/models/consensus.py",
        "estimated_minutes": 5,
        "success_criteria": ["File created", "Empty or with docstring"]
      },
      {
        "step_id": "step_2",
        "sequence": 2,
        "title": "Add imports to consensus.py",
        "action_type": "add_code",
        "file_path": "src/models/consensus.py",
        "line_number": 1,
        "code_to_insert": "from enum import Enum\nfrom pydantic import BaseModel, Field\nfrom typing import List",
        "estimated_minutes": 3,
        "success_criteria": ["Imports added", "No syntax errors"]
      },
      {
        "step_id": "step_3",
        "sequence": 3,
        "title": "Define ConsensusVote enum",
        "action_type": "add_code",
        "file_path": "src/models/consensus.py",
        "line_number": 5,
        "code_to_insert": "class ConsensusVote(str, Enum):\n    \"\"\"Agent voting options\"\"\"\n    AGREE = \"agree\"\n    DISAGREE = \"disagree\"\n    ABSTAIN = \"abstain\"",
        "pattern_source": "src/models/assessment_result.py:line 12 (similar enum)",
        "estimated_minutes": 8,
        "success_criteria": ["Enum defined", "All values present"]
      },
      {
        "step_id": "step_4",
        "sequence": 4,
        "title": "Define AgentVote Pydantic model",
        "action_type": "add_code",
        "file_path": "src/models/consensus.py",
        "line_number": 12,
        "code_to_insert": "class AgentVote(BaseModel):\n    \"\"\"Single agent vote in consensus\"\"\"\n    agent_id: str\n    vote: ConsensusVote\n    confidence: float = Field(ge=0.0, le=1.0)\n    reasoning: Optional[str] = None\n    \n    class Config:\n        json_schema_extra = {\n            \"example\": {\n                \"agent_id\": \"auditor\",\n                \"vote\": \"agree\",\n                \"confidence\": 0.95\n            }\n        }",
        "pattern_source": "src/models/assessment_result.py:line 30 (similar Pydantic model)",
        "estimated_minutes": 15,
        "success_criteria": ["Model defined", "Validation rules work", "Field defaults correct"]
      },
      {
        "step_id": "step_5",
        "sequence": 5,
        "title": "Define ConsensusResult Pydantic model",
        "action_type": "add_code",
        "file_path": "src/models/consensus.py",
        "line_number": 30,
        "code_to_insert": "class ConsensusResult(BaseModel):\n    \"\"\"Aggregated consensus result\"\"\"\n    consensus_round: int\n    votes: List[AgentVote]\n    final_decision: ConsensusVote\n    confidence_level: float\n    timestamp: datetime = Field(default_factory=datetime.utcnow)",
        "pattern_source": "src/models/assessment_result.py (aggregation pattern)",
        "estimated_minutes": 12,
        "success_criteria": ["Model defined", "All required fields present"]
      },
      {
        "step_id": "step_6",
        "sequence": 6,
        "title": "Update src/models/__init__.py",
        "action_type": "modify_code",
        "file_path": "src/models/__init__.py",
        "line_number": 8,
        "before_code": "from .assessment_result import AssessmentResult",
        "code_to_insert": "\nfrom .consensus import ConsensusVote, AgentVote, ConsensusResult",
        "estimated_minutes": 5,
        "success_criteria": ["Import added", "No circular dependencies"]
      },
      {
        "step_id": "step_7",
        "sequence": 7,
        "title": "Verify imports work",
        "action_type": "run_command",
        "file_path": null,
        "code_to_insert": "python -c \"from src.models import ConsensusVote, AgentVote, ConsensusResult; print('OK')\"",
        "estimated_minutes": 2,
        "success_criteria": ["Command succeeds", "No import errors"]
      }
    ],
    
    "file_changes": [
      {
        "file": "src/models/consensus.py",
        "operation": "create",
        "lines_added": 50
      },
      {
        "file": "src/models/__init__.py",
        "operation": "modify",
        "lines_added": 1
      }
    ],
    
    "blockers": [],
    "dependencies": [],
    "rollback_steps": [
      {
        "step": "Delete src/models/consensus.py",
        "step": "Revert src/models/__init__.py to previous version"
      }
    ]
  }
}
```

---

## PART 5: CLI INTEGRATION

```bash
# Generate fully executable roadmap
openagent plan --executable --repository /path/to/openagent

# Generate and save
openagent plan --executable --output executable-roadmap.json

# Show elaborated task
openagent show-task --task-id task_001_001_001 --detailed

# Execute a single step
openagent execute-step --task-id task_001_001_001 --step-id step_3

# Execute all steps in task
openagent execute-task --task-id task_001_001_001
```

---

## PART 6: VALIDATION REQUIREMENTS

Each ElaboratedTask must pass:
- [ ] All steps have file:line references (or N/A for design tasks)
- [ ] No circular dependencies between steps
- [ ] Effort estimate is within ±15% of original
- [ ] Code snippets are syntactically valid
- [ ] All imports are resolvable
- [ ] No conflicts with existing code
- [ ] Rollback steps are defined for code tasks

---

## SUMMARY

This architecture enables:

1. **Abstract → Concrete**: "Build consensus" → "Step 1: Create file, Step 2: Add imports, ..."
2. **Code-Aware**: References actual files, line numbers, patterns
3. **Executable**: Can be run by CoderAgent or developers step-by-step
4. **Verifiable**: Each step has success criteria
5. **Safe**: Includes rollback plans and dependency checking

**Result**: OpenAgent can now plan and execute its own upgrades with surgical precision.

