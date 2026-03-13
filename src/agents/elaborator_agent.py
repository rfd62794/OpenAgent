"""
TaskElaboratorAgent: Converts abstract tasks into concrete, file-aware steps.

Takes a Task and CodebaseMap, outputs ElaboratedTask with file:line references.
"""

import re
import json
from datetime import datetime
from typing import Optional, Dict, Any

from openagent.src.agents.base_agent import BaseAgent
from openagent.src.models.planning.task import Task
from openagent.src.models.code_analysis import (
    CodebaseMap, ElaboratedTask, Step, CodeSnippet, 
    FileChange, StepSkeleton, StepDetail
)
from openagent.src.orchestration.openrouter_llm import OpenRouterLLMAdapter


class TaskElaboratorAgent(BaseAgent):
    """
    Converts abstract tasks into concrete, executable steps.
    """
    
    ELABORATOR_SYSTEM_PROMPT = """You are an expert code elaborator specializing in Python projects.
Output ONLY valid JSON matching the ElaboratedTask schema. Ensure the JSON is complete and well-formatted."""
    
    BLUEPRINT_SYSTEM_PROMPT = """You are an expert technical architect and planner.
Your role is to break down a high-level coding task into a sequence of atomic, logical steps.

Each step should cover one clear implementation detail:
1. File creation
2. Model definition
3. Logic implementation
4. Import updates
5. CLI wiring
6. Verification/testing

Guidelines:
- 4-8 steps per task is ideal.
- No code generation yet—just the skeleton.
- Identify exact file paths and estimated line numbers.

Output MUST be a JSON array of StepSkeleton objects.
Each StepSkeleton object MUST contain:
- step_id: string (e.g., "step_1")
- sequence: integer (1, 2, 3...)
- title: string (short name)
- description: string (detailed goal)
- action_type: string ("create_file", "add_code", "modify_code", "run_command", "review")
- file_path: string (optional)
- line_number: integer (optional)"""

    FLESH_OUT_SYSTEM_PROMPT = """You are an expert Python developer.
Your role is to take a specific step skeleton and generate the exact code and validation criteria for it.

You will be given:
1. The overall task context.
2. The specific step skeleton (what to do).
3. Codebase analysis (existing patterns, files, and classes).

Generate:
- Exact code to insert/add.
- Precise success criteria.
- Realistic effort estimate.
- Validation method (ast_check, import_test, pytest).

Output MUST be a JSON object matching the StepDetail schema:
- step_id: string (matching the skeleton)
- code_to_insert: string (actual code)
- before_code: string (context for replacement, optional)
- after_code: string (context for replacement, optional)
- success_criteria: array of strings
- validation_method: string ("ast_check", "import_test", "pytest", "manual")
- estimated_minutes: integer"""
    
    def __init__(
        self,
        llm_adapter: Optional[OpenRouterLLMAdapter] = None,
        model: str = "deepseek/deepseek-chat",
    ):
        """Initialize the TaskElaboratorAgent."""
        super().__init__(
            name="elaborator",
            description="Converts tasks into executable steps with file references",
            system_prompt=self.ELABORATOR_SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
    
    def execute(self, **kwargs) -> ElaboratedTask:
        """Implementation of abstract execute method."""
        task = kwargs.get("task")
        codebase_map = kwargs.get("codebase_map")
        return self.elaborate_task(task, codebase_map)

    def elaborate_task(
        self,
        task: Task,
        codebase_map: CodebaseMap,
        verbose: bool = False,
    ) -> ElaboratedTask:
        """
        Elaborate a task into concrete steps.
        
        Args:
            task: Abstract task from DesignerAgent
            codebase_map: Project analysis from PythonProjectAnalyzer
            verbose: Whether to print progress
        
        Returns:
            ElaboratedTask with file:line references and steps
        """
        
        if verbose:
            print(f"\n📝 Elaborating: {task.title}")
        
        # Build elaboration prompt
        prompt = self._build_elaboration_prompt(task, codebase_map)
        
        # Call LLM
        llm_response = self._generate(
            prompt=prompt,
            temperature=0.2,  # Lower temperature for precision
            max_tokens=4096,
        )
        
        # Parse response
        elaborated = self._parse_elaborated_task(
            llm_response=llm_response,
            task=task,
        )
        
        if verbose:
            print(f"  ✓ {len(elaborated.steps)} steps, {elaborated.refined_effort_minutes} min")
        
        return elaborated
    
    def _build_elaboration_prompt(
        self,
        task: Task,
        codebase_map: CodebaseMap,
    ) -> str:
        """Build the elaboration prompt"""
        
        target_files_context = ""
        for file_path in task.file_paths:
            if file_path in codebase_map.files:
                file_info = codebase_map.files[file_path]
                target_files_context += f"\n{file_path}:"
                target_files_context += f"\n  Classes: {[c.name for c in file_info.classes]}"
                target_files_context += f"\n  Functions: {[f.name for f in file_info.functions]}"
                target_files_context += f"\n  LOC: {file_info.lines_of_code}"
                target_files_context += f"\n  Imports: {file_info.imports}"
            else:
                target_files_context += f"\n{file_path}: [Target file does not exist yet]"

        prompt = f"""
Task Elaboration Request

TASK: {task.title}
DESCRIPTION: {task.description}
TASK TYPE: {task.task_type}
ORIGINAL ESTIMATE: {task.effort_estimate.likely_minutes} minutes

TARGET FILES: {task.file_paths}

CODEBASE CONTEXT:
- Total Python files: {len(codebase_map.files)}
- Pydantic models detected: {len(codebase_map.pydantic_models)}
- Agents detected: {len(codebase_map.agents)}
- Test files: {len(codebase_map.tests)}

TARGET FILES STRUCTURE:
{target_files_context}

SIMILAR PATTERNS IN CODEBASE (Templates):
- Pydantic models: {codebase_map.pydantic_models[:5]}
- Agents: {codebase_map.agents[:5]}

INSTRUCTIONS:

1. Break the task into 4-8 concrete executable steps.
2. For each step:
   - Assign a unique step_id (step_1, step_2, etc.)
   - Specify the exact action_type.
   - Include the file_path and line_number (use analysis to find where to add/modify).
   - Generate actual code snippets that match OpenAgent patterns.
   - Estimate effort in minutes.
   - Define concrete success_criteria.

3. Refine the effort estimate: break it down into design, implementation, testing, and review.
4. Identify any blockers or dependencies on other tasks or modules.

Return ONLY valid JSON matching the ElaboratedTask schema.
"""
        return prompt
    
    def _parse_elaborated_task(
        self,
        llm_response: dict,
        task: Task,
    ) -> ElaboratedTask:
        """Parse LLM response into ElaboratedTask"""
        
        try:
            response_text = llm_response.get("text", "")
            
            # Extract JSON from potential code blocks
            json_str = response_text
            if "```json" in response_text:
                json_str = response_text.split("```json")[-1].split("```")[0].strip()
            elif "```" in response_text:
                json_str = response_text.split("```")[-1].split("```")[0].strip()
            
            # Sanity check for JSON start/end
            start_idx = json_str.find("{")
            end_idx = json_str.rfind("}")
            if start_idx != -1 and end_idx != -1:
                json_str = json_str[start_idx:end_idx + 1]
            
            parsed = json.loads(json_str)
            
            # Parse steps
            steps = []
            for step_data in parsed.get("steps", []):
                # Ensure all required fields are present with defaults if missing
                if "estimated_minutes" not in step_data:
                    step_data["estimated_minutes"] = 15
                if "validation_method" not in step_data:
                    step_data["validation_method"] = "ast_check"
                if "description" not in step_data:
                    step_data["description"] = step_data.get("title", "")
                steps.append(Step(**step_data))
            
            # Parse code snippets
            code_snippets = []
            for snippet_data in parsed.get("code_snippets", []):
                code_snippets.append(CodeSnippet(**snippet_data))
            
            # Parse file changes
            file_changes = []
            for change_data in parsed.get("file_changes", []):
                file_changes.append(FileChange(**change_data))
                
            # Normalize blockers and dependencies (handle dicts from LLM)
            raw_blockers = parsed.get("blockers", [])
            blockers = []
            for b in raw_blockers:
                if isinstance(b, str):
                    blockers.append(b)
                elif isinstance(b, dict):
                    blockers.append(b.get("description", b.get("title", str(b))))
                else:
                    blockers.append(str(b))
                    
            raw_deps = parsed.get("dependencies", [])
            dependencies = []
            for d in raw_deps:
                if isinstance(d, str):
                    dependencies.append(d)
                elif isinstance(d, dict):
                    dependencies.append(d.get("description", d.get("task_id", str(d))))
                else:
                    dependencies.append(str(d))

            # Create elaborated task
            elaborated = ElaboratedTask(
                task_id=task.task_id,
                title=task.title,
                original_task=task.model_dump(),
                steps=steps,
                code_snippets=code_snippets,
                required_imports=parsed.get("required_imports", []),
                file_changes=file_changes,
                refined_effort_minutes=parsed.get("refined_effort_minutes", task.effort_estimate.likely_minutes),
                refined_risk_level=parsed.get("refined_risk_level", "medium"),
                blockers=blockers,
                dependencies=dependencies,
                execution_order=parsed.get("execution_order", list(range(1, len(steps) + 1))),
                rollback_steps=[] # Could populate if LLM provides
            )
            
            return elaborated
        
        except Exception as e:
            # Try to fix common JSON errors before giving up
            try:
                # 1. Basic Cleaning
                # Remove trailing commas in objects and arrays
                cleaned_json = re.sub(r',\s*([\]}])', r'\1', json_str)
                
                # 2. Advanced Fixing: Handle unescaped internal quotes in strings
                # This is common in code snippets. We look for patterns like "... "code": "print("hello")", ..."
                # and try to escape internal quotes. This is complex, so we'll try a simpler approach first:
                # Just ensuring double quotes that are part of JSON structure are preserved, 
                # and internal ones are escaped.
                
                # Try simple cleaning first
                try:
                    parsed = json.loads(cleaned_json)
                    return self._parse_json_dict(parsed, task)
                except Exception:
                    # If still failing, try to find the JSON start/end again 
                    # in case there was prefix/suffix noise
                    match = re.search(r'\{.*\}', json_str, re.DOTALL)
                    if match:
                        cleaned_json = match.group(0)
                        parsed = json.loads(cleaned_json)
                        return self._parse_json_dict(parsed, task)
                    raise e
            except Exception as final_err:
                # Fallback for parsing errors
                print(f"Error parsing elaborated task: {final_err}")
                return ElaboratedTask(
                    task_id=task.task_id,
                    title=task.title,
                    original_task=task.model_dump(),
                    steps=[],
                    refined_effort_minutes=task.effort_estimate.likely_minutes,
                    refined_risk_level="high",
                    blockers=[f"Failed to parse LLM response: {str(final_err)}"],
                    execution_order=[]
                )

    def blueprint_task(
        self,
        task: Task,
        verbose: bool = False,
    ) -> List[StepSkeleton]:
        """
        Pass 1: Generate step outlines (skeletons) without code.
        """
        if verbose:
            print(f"  Pass 1: Blueprinting steps for '{task.title}'...")

        prompt = f"""
Task: {task.title}
Goal: {task.description}
Task Type: {task.task_type}
Target Files: {task.file_paths}

Break this task into 4-8 atomic implementation steps (skeletons).
"""
        llm_response = self._generate(
            prompt=prompt,
            system_prompt=self.BLUEPRINT_SYSTEM_PROMPT,
            temperature=0.3,
            max_tokens=2000,
        )

        skeletons = self._parse_step_skeletons(llm_response.get("text", ""))
        
        if verbose:
            print(f"    ✓ Blueprinted {len(skeletons)} steps")
            
        return skeletons

    def flesh_out_step(
        self,
        skeleton: StepSkeleton,
        codebase_map: CodebaseMap,
        task_context: dict,
        verbose: bool = False,
    ) -> StepDetail:
        """
        Pass 2: Generate exact code and details for a single step.
        """
        if verbose:
            print(f"    Pass 2: Fleshing out '{skeleton.title}'...")

        # Build context from codebase map if file exists
        file_context = ""
        if skeleton.file_path and skeleton.file_path in codebase_map.files:
            info = codebase_map.files[skeleton.file_path]
            file_context = f"Target File: {skeleton.file_path}\nClasses: {[c.name for c in info.classes]}\nFunctions: {[f.name for f in info.functions]}"

        prompt = f"""
GLOBAL TASK CONTEXT:
Title: {task_context.get('title')}
Description: {task_context.get('description')}

SPECIFIC STEP TO FLESH OUT:
Step ID: {skeleton.step_id}
Title: {skeleton.title}
Action: {skeleton.action_type}
File: {skeleton.file_path or 'N/A'}
Line: {skeleton.line_number or 'N/A'}
Description: {skeleton.description}

CODEBASE CONTEXT:
{file_context}

Generate the exact implementation details (code, validation, effort).
"""
        llm_response = self._generate(
            prompt=prompt,
            system_prompt=self.FLESH_OUT_SYSTEM_PROMPT,
            temperature=0.2, # Low for precision
            max_tokens=4000,
        )

        detail = self._parse_step_detail(llm_response.get("text", ""), skeleton)
        
        if verbose:
            print(f"      ✓ Detail generated ({detail.estimated_minutes} min)")
            
        return detail

    def _parse_step_skeletons(self, text: str) -> List[StepSkeleton]:
        """Parse the blueprint JSON array of skeletons."""
        try:
            json_str = self._extract_json(text)
            data = json.loads(json_str)
            if not isinstance(data, list):
                if isinstance(data, dict) and "steps" in data:
                    data = data["steps"]
                else:
                    data = [data]
            
            # Heuristic fix for missing fields
            sanitized_data = []
            for i, item in enumerate(data):
                if not isinstance(item, dict):
                    continue
                    
                # Fix 'step' -> 'sequence' and 'step_id'
                if "step" in item and "sequence" not in item:
                    try:
                        item["sequence"] = int(item["step"])
                    except (ValueError, TypeError):
                        item["sequence"] = i + 1
                
                if "sequence" not in item:
                    item["sequence"] = i + 1
                    
                if "step_id" not in item:
                    item["step_id"] = f"step_{item['sequence']}"
                
                # Default title/description if missing
                if "title" not in item:
                    item["title"] = item.get("description", f"Step {item['sequence']}")[:50]
                
                if "description" not in item:
                    item["description"] = item.get("title", f"Implementation step {item['sequence']}")
                    
                # Default action if missing
                if "action_type" not in item:
                    item["action_type"] = "modify_code"
                    
                sanitized_data.append(item)
            
            return [StepSkeleton(**item) for item in sanitized_data]
        except Exception as e:
            print(f"Error parsing step skeletons: {e}")
            return []

    def _parse_step_detail(self, text: str, skeleton: StepSkeleton) -> StepDetail:
        """Parse the flesh-out JSON object for a single step."""
        json_str = ""
        try:
            json_str = self._extract_json(text)
            data = json.loads(json_str)
            
            # Ensure step_id consistency
            data["step_id"] = skeleton.step_id
            
            # Defaults for StepDetail
            if "success_criteria" not in data:
                data["success_criteria"] = [f"Complete {skeleton.title}"]
            if "validation_method" not in data:
                data["validation_method"] = "ast_check"
            if "estimated_minutes" not in data:
                data["estimated_minutes"] = 15
                
            return StepDetail(**data)
        except Exception as e:
            # Fallback for parsing errors in a single step
            print(f"Error parsing step detail for {skeleton.step_id}: {e}")
            
            # Try once to clean JSON if it was a formatting error
            try:
                cleaned = re.sub(r',\s*([\]}])', r'\1', json_str)
                data = json.loads(cleaned)
                data["step_id"] = skeleton.step_id
                
                # Apply defaults again
                if "success_criteria" not in data:
                    data["success_criteria"] = [f"Complete {skeleton.title}"]
                if "validation_method" not in data:
                    data["validation_method"] = "ast_check"
                if "estimated_minutes" not in data:
                    data["estimated_minutes"] = 15
                    
                return StepDetail(**data)
            except Exception:
                pass
                
            return StepDetail(
                step_id=skeleton.step_id,
                code_to_insert=f"# TODO: Implement {skeleton.title}",
                estimated_minutes=15,
                success_criteria=[f"Identify implementation for {skeleton.title}"],
                validation_method="manual"
            )

    def _extract_json(self, text: str) -> str:
        """Robustly extract JSON from LLM text."""
        if "```json" in text:
            text = text.split("```json")[-1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[-1].split("```")[0].strip()
        
        start = text.find("[")
        obj_start = text.find("{")
        
        if start == -1 or (obj_start != -1 and obj_start < start):
            start = obj_start
            
        end = text.rfind("]")
        obj_end = text.rfind("}")
        
        if end == -1 or (obj_end != -1 and obj_end > end):
            end = obj_end
            
        if start != -1 and end != -1:
            return text[start:end+1]
        return text

    def _parse_json_dict(self, parsed: Dict[str, Any], task: Task) -> ElaboratedTask:
        """Helper to create ElaboratedTask from a successfully parsed dictionary."""
        # Parse steps
        steps = []
        for step_data in parsed.get("steps", []):
            if "estimated_minutes" not in step_data:
                step_data["estimated_minutes"] = 15
            if "validation_method" not in step_data:
                step_data["validation_method"] = "ast_check"
            if "description" not in step_data:
                step_data["description"] = step_data.get("title", "")
            steps.append(Step(**step_data))
        
        # Parse code snippets
        code_snippets = []
        for snippet_data in parsed.get("code_snippets", []):
            code_snippets.append(CodeSnippet(**snippet_data))
        
        # Parse file changes
        file_changes = []
        for change_data in parsed.get("file_changes", []):
            file_changes.append(FileChange(**change_data))
            
        # Normalize blockers and dependencies (handle dicts from LLM)
        raw_blockers = parsed.get("blockers", [])
        blockers = []
        for b in raw_blockers:
            if isinstance(b, str):
                blockers.append(b)
            elif isinstance(b, dict):
                blockers.append(b.get("description", b.get("title", str(b))))
            else:
                blockers.append(str(b))
                
        raw_deps = parsed.get("dependencies", [])
        dependencies = []
        for d in raw_deps:
            if isinstance(d, str):
                dependencies.append(d)
            elif isinstance(d, dict):
                dependencies.append(d.get("description", d.get("task_id", str(d))))
            else:
                dependencies.append(str(d))

        # Create elaborated task
        elaborated = ElaboratedTask(
            task_id=task.task_id,
            title=task.title,
            original_task=task.model_dump(),
            steps=steps,
            code_snippets=code_snippets,
            required_imports=parsed.get("required_imports", []),
            file_changes=file_changes,
            refined_effort_minutes=parsed.get("refined_effort_minutes", task.effort_estimate.likely_minutes),
            refined_risk_level=parsed.get("refined_risk_level", "medium"),
            blockers=blockers,
            dependencies=dependencies,
            execution_order=parsed.get("execution_order", list(range(1, len(steps) + 1))),
            rollback_steps=[]
        )
        return elaborated
