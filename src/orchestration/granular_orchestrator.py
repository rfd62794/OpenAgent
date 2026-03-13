"""
GranularPlanningOrchestrator: Multi-pass system for granular planning.

Pass 1: DesignerAgent (goals -> phases -> milestones -> tasks)
Pass 2: PythonProjectAnalyzer (codebase analysis)
Pass 3: TaskElaboratorAgent (tasks -> steps with file:line refs)
Pass 4: Verification (optional)
"""

import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime

from openagent.src.analysis.project_analyzer import PythonProjectAnalyzer
from openagent.src.agents.elaborator_agent import TaskElaboratorAgent
from openagent.src.models.code_analysis import ExecutableRoadmap, CodebaseMap
from openagent.src.models.planning.roadmap import Roadmap
from openagent.src.models.planning.task import Task


class GranularPlanningOrchestrator:
    """
    Multi-pass orchestrator for granular planning.
    
    Transforms: Assessment -> Granular, executable roadmap
    """
    
    def __init__(self):
        """Initialize the orchestrator"""
        self.analyzer_class = PythonProjectAnalyzer
        self.elaborator = TaskElaboratorAgent()
    
    def generate_executable_roadmap(
        self,
        roadmap: Roadmap,
        repository_path: str,
        verbose: bool = True,
    ) -> ExecutableRoadmap:
        """
        Generate fully granular, executable roadmap.
        
        Pass 1: Use provided roadmap (DesignerAgent output - DONE)
        Pass 2: Analyze project structure
        Pass 3: Elaborate each task
        Pass 4: Verify (optional)
        """
        
        if verbose:
            print("\n" + "=" * 60)
            print("GRANULAR PLANNING ORCHESTRATOR")
            print("=" * 60)
        
        # Pass 1: Already have roadmap
        if verbose:
            print(f"\n[Pass 1/4] Roadmap structure ready: {roadmap.roadmap_id}")
            print(f"  Goals: {len(roadmap.goals)}")
            print(f"  Phases: {len(roadmap.phases)}")
            print(f"  Milestones: {len(roadmap.milestones)}")
            print(f"  Tasks: {len(roadmap.tasks)}")
        
        # Pass 2: Analyze project
        if verbose:
            print(f"\n[Pass 2/4] Analyzing project structure at {repository_path}...")
        
        analyzer = self.analyzer_class(repository_path)
        codebase_map = analyzer.analyze(verbose=verbose)
        
        if verbose:
            print(f"  ✓ Analyzed {len(codebase_map.files)} files")
            print(f"  ✓ Found {len(codebase_map.pydantic_models)} Pydantic models")
            print(f"  ✓ Found {len(codebase_map.agents)} Agents")
        
        # Pass 3: Elaborate each task
        if verbose:
            print(f"\n[Pass 3/4] Elaborating tasks into steps...")
        
        elaborated_tasks = []
        total_effort = 0
        
        # Roadmap should have a list of tasks
        # Each task in roadmap is usually a Pydantic model
        for task in roadmap.tasks:
            elaborated = self.elaborator.elaborate_task(
                task=task,
                codebase_map=codebase_map,
                verbose=verbose,
            )
            elaborated_tasks.append(elaborated)
            total_effort += elaborated.refined_effort_minutes
        
        if verbose:
            print(f"  ✓ Elaborated {len(elaborated_tasks)} tasks")
            print(f"  ✓ Total effort: {total_effort} minutes ({total_effort // 60} hours)")
        
        # Combine into executable roadmap
        executable_roadmap = ExecutableRoadmap(
            roadmap=roadmap.model_dump(),
            codebase_map=codebase_map,
            elaborated_tasks=elaborated_tasks,
            generated_at=datetime.utcnow(),
            execution_order=[t.task_id for t in elaborated_tasks],
            parallel_tasks=[], # Could be inferred from dependencies later
            summary={
                "total_tasks": len(elaborated_tasks),
                "total_steps": sum(len(t.steps) for t in elaborated_tasks),
                "total_effort_minutes": total_effort,
                "files_to_create": list(set(
                    change.file for task in elaborated_tasks
                    for change in task.file_changes
                    if change.operation == "create"
                )),
                "files_to_modify": list(set(
                    change.file for task in elaborated_tasks
                    for change in task.file_changes
                    if change.operation == "modify"
                )),
            }
        )
        
        if verbose:
            print(f"\n✅ Executable roadmap generated")
            print(f"  Output summary: Tasks={len(elaborated_tasks)}, Steps={executable_roadmap.summary['total_steps']}")
        
        return executable_roadmap
    
    def save_executable_roadmap(
        self,
        executable_roadmap: ExecutableRoadmap,
        output_path: str,
    ) -> str:
        """Save executable roadmap to JSON"""
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(
            json.dumps(executable_roadmap.model_dump(), indent=2, default=str),
            encoding="utf-8"
        )
        
        return str(output_file)
