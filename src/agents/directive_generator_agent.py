"""
Generates directives for the Coding Agent to execute.
Creates human-readable, actionable directives.
"""

import json
from pathlib import Path
from typing import Optional, List, Any
from src.agents.base_agent import BaseAgent
from src.models.planning.task import Task
from src.models.code_analysis import CodebaseMap
from src.analysis.directive_tracker import DirectiveTracker


class DirectiveGeneratorAgent(BaseAgent):
    """Generates actionable directives from tasks"""
    
    SYSTEM_PROMPT = """You are an expert at writing clear, actionable directives for developers.

Given a task with concrete steps, generate a directive that:
1. Is human-readable
2. Specifies exact file paths
3. Includes success criteria
4. References existing patterns
5. Can be directly executed

Format as markdown with clear sections."""
    
    def __init__(self, llm_adapter=None, model="deepseek/deepseek-chat"):
        super().__init__(
            name="directive_generator",
            description="Generates directives for Coding Agent",
            system_prompt=self.SYSTEM_PROMPT,
            llm_adapter=llm_adapter,
            model=model,
        )
        self.directive_tracker = DirectiveTracker()
    
    def execute(self, **kwargs) -> Any:
        """Implementation of abstract execute method."""
        directive_number = kwargs.get("directive_number")
        task_title = kwargs.get("task_title")
        elaborated_task = kwargs.get("elaborated_task")
        codebase_map = kwargs.get("codebase_map")
        
        return self.generate_directive(
            directive_number=directive_number,
            task_title=task_title,
            elaborated_task=elaborated_task,
            codebase_map=codebase_map
        )
    
    def generate_directive(
        self,
        directive_number: int,
        task_title: str,
        elaborated_task: dict,
        codebase_map: CodebaseMap,
    ) -> str:
        """Generate a directive from an elaborated task"""
        
        # Record in tracker
        record = self.directive_tracker.add_directive(
            directive_number=directive_number,
            title=task_title,
            objective=f"Execute elaborated task: {task_title}",
        )
        record.start()
        
        # Build prompt
        prompt = f"""
Task: {task_title}
Steps: {len(elaborated_task.get('steps', []))}

Generate a directive for the Coding Agent to execute this task.

Include:
1. Clear objective
2. For each step:
   - What to do
   - Exact file path
   - Code snippet or instruction
   - Success criteria
3. Verification steps
4. Rollback procedure

Steps to implement:
{json.dumps(elaborated_task.get('steps', []), indent=2)}
"""
        
        response = self._generate(prompt=prompt, temperature=0.3, max_tokens=4000)
        directive_text = response.get("text", "")
        
        # Save directive to file
        directive_file = Path("logs/directives") / f"directive_{directive_number}.md"
        directive_file.parent.mkdir(parents=True, exist_ok=True)
        directive_file.write_text(directive_text, encoding="utf-8")
        
        record.results = {"directive_file": str(directive_file)}
        self.directive_tracker.save_record(record)
        
        return directive_text
