"""
TaskElaboratorAgent: Converts abstract tasks into concrete, file-aware steps.

Takes a Task and CodebaseMap, outputs ElaboratedTask with file:line references.
"""

import re
import json
from datetime import datetime
from typing import Optional, Dict, Any

from src.agents.base_agent import BaseAgent
from src.models.planning.task import Task
from src.models.code_analysis import (
    CodebaseMap, ElaboratedTask, Step, CodeSnippet, 
    FileChange, StepSkeleton, StepDetail
)
from src.orchestration.openrouter_llm import OpenRouterLLMAdapter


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
        Elaborate a task into concrete steps using the surgical method.
        """
        return self.elaborate_task_surgical(task, codebase_map, verbose)

    def elaborate_task_surgical(
        self,
        task: Task,
        codebase_map: CodebaseMap,
        verbose: bool = False,
    ) -> ElaboratedTask:
        """Surgical elaboration with retry on failure"""
        
        if verbose:
            print(f"\n📋 Surgical Elaboration: {task.title}")
        
        # PASS 1: Blueprint
        if verbose:
            print("  Pass 1: Blueprinting steps...")
        
        skeletons = self.blueprint_task(task, verbose=verbose)
        
        if not skeletons:
            raise Exception("Failed to blueprint task")
        
        if verbose:
            print(f"  ✓ Blueprinted {len(skeletons)} steps")
        
        # PASS 2: Flesh out with retry
        if verbose:
            print("  Pass 2: Fleshing out steps...")
        
        details = []
        total_effort = 0
        
        for skeleton in skeletons:
            # Try up to 2 times per step
            max_attempts = 2
            detail = None
            
            for attempt in range(max_attempts):
                try:
                    detail = self.flesh_out_step(
                        skeleton=skeleton,
                        codebase_map=codebase_map,
                        task_context={"title": task.title, "description": task.description},
                        verbose=verbose,
                    )
                    
                    # Validation passed, break
                    if detail:
                        break
                
                except Exception as e:
                    if attempt < max_attempts - 1:
                        if verbose:
                            print(f"    Retry {skeleton.title}...")
                    else:
                        if verbose:
                            print(f"    Using fallback for {skeleton.title}")
                        # Use fallback
                        detail = StepDetail(
                            step_id=skeleton.step_id,
                            code_to_insert=f"# {skeleton.title}\n# TODO: Implement",
                            estimated_minutes=skeleton.estimated_minutes_min if hasattr(skeleton, 'estimated_minutes_min') else 15,
                            success_criteria=[f"{skeleton.title} completed"],
                        )
            
            if detail:
                details.append(detail)
                total_effort += detail.estimated_minutes
        
        if verbose:
            print(f"  ✓ Fleshed out {len(details)} steps ({total_effort} min total)")
        
        # ASSEMBLE: Combine skeleton + detail into Step objects
        steps = []
        for skeleton, detail in zip(skeletons, details):
            step = Step(
                step_id=skeleton.step_id,
                sequence=skeleton.sequence,
                title=skeleton.title,
                description=skeleton.description,
                action_type=skeleton.action_type,
                file_path=skeleton.file_path,
                line_number=skeleton.line_number,
                code_to_insert=detail.code_to_insert,
                before_code=detail.before_code,
                after_code=detail.after_code,
                pattern_source=detail.pattern_source,
                estimated_minutes=detail.estimated_minutes,
                success_criteria=detail.success_criteria,
                validation_method=detail.validation_method,
                rollback_action=detail.rollback_action,
            )
            steps.append(step)
        
        # Create ElaboratedTask
        elaborated = ElaboratedTask(
            task_id=task.task_id,
            title=task.title,
            original_task=task.model_dump(),
            steps=steps,
            refined_effort_minutes=total_effort,
            refined_risk_level="low" if total_effort < 120 else "medium",
        )
        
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

        # CONSTRAINT: Handle create vs modify based on actual file existence
        existing_files = list(codebase_map.files.keys())
        
        if skeleton.action_type == "modify_code" and skeleton.file_path:
            if skeleton.file_path not in existing_files:
                if verbose:
                    print(f"    ⚠️  Note: {skeleton.file_path} doesn't exist, converting to 'create_file'")
                skeleton.action_type = "create_file"
        
        elif skeleton.action_type == "create_file" and skeleton.file_path:
            if skeleton.file_path in existing_files:
                if verbose:
                    print(f"    ⚠️  Note: {skeleton.file_path} already exists, converting to 'modify_code'")
                skeleton.action_type = "modify_code"

        # Build context from codebase map if file exists
        file_context = ""
        if skeleton.file_path and skeleton.file_path in codebase_map.files:
            info = codebase_map.files[skeleton.file_path]
            # Get full file content from repository if possible
            # (Note: codebase_map might already have it, but repository_path is needed)
            # For now, use info content if available or include a placeholder for standard files
            file_content = ""
            try:
                # Assuming current working directory is repo root as per orchestrator pattern
                p = Path(skeleton.file_path)
                if p.exists():
                    file_content = p.read_text(encoding="utf-8")
            except Exception:
                pass
                
            file_context = f"Target File: {skeleton.file_path}\n"
            file_context += f"Classes: {[c.name for c in info.classes]}\n"
            file_context += f"Functions: {[f.name for f in info.functions]}\n"
            
            if file_content:
                # Only include for modify_code to save tokens on create_file
                if skeleton.action_type == "modify_code":
                    file_context += f"\nFILE CONTENT:\n---\n{file_content}\n---\n"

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
        """Parse step detail JSON with fallback logic"""
        
        try:
            # Extract JSON from response
            json_str = self._extract_json(text)
            
            # Parse
            data = json.loads(json_str)
            
            # Ensure step_id matches
            data["step_id"] = skeleton.step_id
            
            # VALIDATION: Ensure required fields based on action_type
            if skeleton.action_type == "modify_code":
                # modify_code REQUIRES before_code
                if "before_code" not in data or not data.get("before_code"):
                    data["before_code"] = f"# Modify {skeleton.title}"
            
            if skeleton.action_type in ["add_code", "modify_code"]:
                # Both need code_to_insert
                if "code_to_insert" not in data or not data.get("code_to_insert"):
                    data["code_to_insert"] = f"# {skeleton.title}\n# TODO: Implement"
            
            # Ensure estimated_minutes is valid
            if "estimated_minutes" not in data or data.get("estimated_minutes", 0) <= 0:
                data["estimated_minutes"] = skeleton.estimated_minutes_min if hasattr(skeleton, 'estimated_minutes_min') else 15
            
            # Ensure success_criteria exists
            if "success_criteria" not in data or not data.get("success_criteria"):
                data["success_criteria"] = [f"{skeleton.title} completed"]
            
            # Convert to StepDetail
            detail = StepDetail(**data)
            return detail
        
        except json.JSONDecodeError as e:
            print(f"  ⚠️  JSON parse error for {skeleton.step_id}: {e}")
            print(f"      Using fallback details")
            
            # FALLBACK: Create minimal valid StepDetail
            return StepDetail(
                step_id=skeleton.step_id,
                code_to_insert=f"# {skeleton.title}\n# TODO: Implement",
                before_code=f"# Before: {skeleton.title}" if skeleton.action_type == "modify_code" else None,
                estimated_minutes=skeleton.estimated_minutes_min if hasattr(skeleton, 'estimated_minutes_min') else 15,
                success_criteria=[f"{skeleton.title} completed"],
            )
        
        except Exception as e:
            print(f"  ⚠️  Unexpected error for {skeleton.step_id}: {e}")
            
            # FALLBACK: Minimal valid step
            return StepDetail(
                step_id=skeleton.step_id,
                code_to_insert=f"# {skeleton.title}\n# TODO: Implement",
                estimated_minutes=skeleton.estimated_minutes_min if hasattr(skeleton, 'estimated_minutes_min') else 15,
                success_criteria=[f"{skeleton.title} completed"],
            )

    def _extract_json(self, text: str) -> str:
        """Extract JSON from LLM response with better error handling"""
        
        # Try markdown code blocks first
        if "```json" in text:
            try:
                json_str = text.split("```json")[1].split("```")[0].strip()
                # Quick validation
                json.loads(json_str)
                return json_str
            except:
                pass
        
        if "```" in text:
            try:
                json_str = text.split("```")[1].split("```")[0].strip()
                json.loads(json_str)
                return json_str
            except:
                pass
        
        # Try to find JSON object or array
        text = text.strip()
        
        # Find first { or [
        start = -1
        for i, char in enumerate(text):
            if char in "[{":
                start = i
                break
        
        if start == -1:
            raise ValueError("No JSON found in response")
        
        # Find matching closing bracket with better logic
        depth = 0
        in_string = False
        escape_next = False
        end = start
        
        for i in range(start, len(text)):
            char = text[i]
            
            if escape_next:
                escape_next = False
                continue
            
            if char == "\\":
                escape_next = True
                continue
            
            if char == '"' and not escape_next:
                in_string = not in_string
                continue
            
            if in_string:
                continue
            
            if char in "[{":
                depth += 1
            elif char in "]}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        
        json_str = text[start:end]
        
        # Try to parse to validate
        json.loads(json_str)
        
        return json_str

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
