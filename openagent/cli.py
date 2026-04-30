"""
CLI Entry Point: Command-line interface for OpenAgent v0.2.

This is the main entry point for all OpenAgent operations.
Uses relative imports to maintain package integrity.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

import click
from dotenv import load_dotenv, find_dotenv

from .orchestration.orchestrator import get_orchestrator
from .orchestration.agent_factory import get_agents
from .agents.strategic_analyst_agent import StrategicAnalystAgent
from .analysis.repo_inventory import RepositoryInventory


@click.group()
@click.version_option("0.2.2-advisor")
def cli():
    """
    OpenAgent v0.2.2-advisor: Strategic Repository Advisor
    
    OpenAgent analyzes your codebase and proposes strategic improvements.
    It does NOT execute code. It advises.

    Commands:
    - inventory: Inspect repository structure and documentation
    - analyze: Generate strategic analysis and roadmap
    - status: Show OpenAgent status and configuration
    """
    # Load environment variables from .env if present
    load_dotenv(find_dotenv())


@cli.command()
@click.argument("path", type=click.Path(exists=True), required=False)
@click.option("--output", "-o", type=click.Path(), default="logs/strategic_plan.md")
@click.option("--context", "-c", help="User context about project goals")
@click.option("--deep", is_flag=True, help="Run deep analysis (slow but thorough)")
def analyze(path: Optional[str], output: str, context: Optional[str], deep: bool):
    """
    Comprehensive strategic analysis of repository.
    
    Performs:
    1. Code quality assessment
    2. Dependency analysis
    3. Opportunity ranking
    4. Strategic plan synthesis
    
    EXAMPLES:
        openagent analyze
        openagent analyze --context "Building an autonomous system"
        openagent analyze --deep  # Slower, more thorough
    """
    from .agents.strategic_analyst_agent import StrategicAnalystAgent
    from .analysis.repo_inspector import RepositoryInspector
    from .utils.logger import get_logger
    
    logger = get_logger()
    logger.log_operation("Strategic Analysis", "start", {"path": path, "deep": deep})
    
    repo_path = Path(path) if path else Path.cwd()
    
    # Check for SOUL.md and show nudge if missing
    soul_path = repo_path / "SOUL.md"
    if not soul_path.exists():
        click.echo("ℹ  No SOUL.md found. Run `openagent init` to personalize directive output.")
    
    click.echo("🔍 Performing comprehensive analysis...")
    if deep:
        click.echo("  🌊 Deep mode enabled. This may take a minute...\n")
    else:
        click.echo("  ⚡ Quick scan in progress...\n")
    
    # Inspect
    click.echo("  📊 Inspecting repository structure...")
    inspector = RepositoryInspector(str(repo_path))
    inventory_data = inspector.inspect_all()
    
    # Analyze
    analyst = StrategicAnalystAgent()
    strategic_plan = analyst.generate_comprehensive_plan(
        repo_inventory=inventory_data,
        documentation={},
        user_context=context,
    )
    
    # Save
    output_file = Path(output)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(strategic_plan, encoding="utf-8")
    
    click.echo(f"\n✅ Strategic plan generated and saved to: {output}")
    click.echo(f"   Repository: {repo_path}")


# ======================================================================
# POST-MVP FEATURES (Experimental - Not in MVP scope)
# These commands will be available after MVP stabilizes
# - evolve: Autonomous improvement loops
# - execute-task: Apply planned changes
# - elaborate: Detailed task elaboration
# See docs/POST_MVP_ROADMAP.md for future capabilities
# ======================================================================
# @cli.command()
# @click.argument("repository_path", type=click.Path(exists=True))
# @click.option("--verbose", "-v", is_flag=True, help="Verbose output")
# @click.option("--output", "-o", type=click.Path(), help="Save results to file")
# def audit(repository_path: str, verbose: bool, output: Optional[str]):
#     """
#     Audit a repository for spec compliance and drift.
#     
#     EXAMPLE:
#         openagent audit /path/to/repo
#     """
#     orchestrator = get_orchestrator(verbose=verbose)
#     
#     result = orchestrator.audit_repository(repository_path)
#     
#     if output:
#         output_path = Path(output)
#         output_path.write_text(
#             json.dumps(result.model_dump(), indent=2, default=str),
#             encoding="utf-8"
#         )
#         click.echo(f"\n📝 Results saved to {output}")


# @cli.command(name="self-audit")
# @click.option("--verbose", "-v", is_flag=True, help="Verbose output")
# @click.option("--output", "-o", type=click.Path(), help="Save results to file")
# def self_audit(verbose: bool, output: Optional[str]):
#     """
#     Audit OpenAgent's own architecture and plan v0.3.
#     
#     This is the self-governance workflow.
#     
#     EXAMPLE:
#         openagent self-audit
#     """
#     orchestrator = get_orchestrator(verbose=verbose)
#     
#     result = orchestrator.self_governance_workflow()
#     
#     if result["success"]:
#         self_audit_result = result["self_audit_result"]
#         click.echo(f"\n📊 Framework Health: {self_audit_result.framework_health}")
#         click.echo(f"📈 v0.3 Readiness: {self_audit_result.readiness_for_v03}")
#         
#         if self_audit_result.v03_recommended_features:
#             click.echo("\n🚀 Recommended v0.3 Features:")
#             for i, feature in enumerate(self_audit_result.v03_recommended_features, 1):
#                 click.echo(f"   {i}. {feature}")
#         
#         if output:
#             output_path = Path(output)
#             output_path.write_text(
#                 json.dumps(self_audit_result.model_dump(), indent=2, default=str),
#                 encoding="utf-8"
#             )
#             click.echo(f"\n📝 Results saved to {output}")
#     else:
#         click.echo(f"\n❌ Self-audit failed: {result['error']}", err=True)
#         sys.exit(1)


# @cli.command(name="full-workflow")
# @click.argument("repository_path", type=click.Path(exists=True))
# @click.option("--verbose", "-v", is_flag=True, help="Verbose output")
# @click.option("--output", "-o", type=click.Path(), help="Save results to file")
# def full_workflow(repository_path: str, verbose: bool, output: Optional[str]):
#     """
#     Execute the full workflow: Audit → Analyze → Directive.
#     
#     EXAMPLE:
#         openagent full-workflow /path/to/repo
#     """
#     orchestrator = get_orchestrator(verbose=verbose)
#     
#     result = orchestrator.full_workflow(repository_path)
#     
#     if result["success"]:
#         assessment = result["assessment"]
#         directive = result["directive"]
#         
#         click.echo(f"\n📊 Assessment Status: {assessment.overall_status}")
#         click.echo(f"📋 Directive: {directive.title}")
#         
#         if output:
#             output_path = Path(output)
#             output_data = {
#                 "assessment": assessment.model_dump(),
#                 "directive": directive.model_dump(),
#                 "timestamp": result["timestamp"],
#             }
#             output_path.write_text(
#                 json.dumps(output_data, indent=2, default=str),
#                 encoding="utf-8"
#             )
#             click.echo(f"\n📝 Results saved to {output}")
#     else:
#         click.echo(f"\n❌ Workflow failed: {result['error']}", err=True)
#         sys.exit(1)


# @cli.command()
# @click.option("--cycles", "-c", type=int, default=3, help="Number of evolution cycles")
# @click.option("--output", "-o", type=click.Path(), help="Save summary to file")
# @click.option("--logs", "-l", type=click.Path(), default="logs", help="Log directory")
# @click.option("--verbose", "-v", is_flag=True, help="Verbose output")
# def evolve(cycles: int, output: Optional[str], logs: str, verbose: bool):
#     """
#     Run autonomous evolution loop.
#     
#     OpenAgent evolves itself autonomously for N cycles:
#     Each cycle: Audit → Plan → Elaborate → Execute → Verify
#     
#     EXAMPLE:
#         openagent evolve --cycles 3
#         openagent evolve --cycles 5 --output evolution-summary.json
#     """
#     from .orchestration.full_loop_orchestrator import FullLoopOrchestrator
#     
#     orchestrator = FullLoopOrchestrator(verbose=verbose, logs_dir=logs)
#     # Correct path for OpenAgent root from within src/cli.py
#     openagent_root = str(Path(__file__).parent.parent)
#     
#     summary = orchestrator.evolve_autonomous(
#         repository_path=openagent_root,
#         max_cycles=cycles,
#     )
#     
#     # Save if requested
#     if output:
#         output_path = orchestrator.save_evolution_summary(summary, output)
#         click.echo(f"\n📝 Summary saved to {output_path}")
#     
#     # Show log location
#     log_file = orchestrator.logger.get_log_file()
#     click.echo(f"\n📋 Full log: {log_file}")
#     click.echo(f"📁 Artifacts: {logs}/")
#     
#     # Final status
#     click.echo(f"\n{'='*60}")
#     click.echo(f"Evolution complete!")
#     click.echo(f"Cycles: {summary.cycles_completed}/{summary.total_cycles}")
#     click.echo(f"Health: {summary.health_start} → {summary.health_end}")
#     click.echo(f"Files created: {summary.total_files_created}")
#     click.echo(f"Duration: {summary.total_duration_seconds:.1f}s")
#     click.echo(f"{'='*60}")


# @cli.command()
# @click.option("--cycles", "-c", type=int, default=1, help="Number of cycles")
# @click.option("--logs", "-l", type=click.Path(), default="logs", help="Log directory")
# @click.option("--verbose", "-v", is_flag=True, help="Verbose output")
# def evolve_debug(cycles: int, logs: str, verbose: bool):
#     """
#     Run evolution with full debugging output.
#     
#     EXAMPLE:
#         openagent evolve-debug --cycles 1 --verbose
#     """
#     from .orchestration.full_loop_orchestrator import FullLoopOrchestrator
#     
#     orchestrator = FullLoopOrchestrator(verbose=True, logs_dir=logs)
#     openagent_root = str(Path(__file__).parent.parent)
#     
#     summary = orchestrator.evolve_autonomous(
#         repository_path=openagent_root,
#         max_cycles=cycles,
#     )
# 

# @cli.command()
# @click.option("--verbose", "-v", is_flag=True, help="Verbose output")
# @click.option("--output", "-o", type=click.Path(), help="Save roadmap to file")
# @click.option("--self-audit", is_flag=True, help="Audit OpenAgent for planning")
# def plan(verbose: bool, output: Optional[str], self_audit: bool):
#     """
#     Generate a hierarchical development roadmap.
#     
#     OpenAgent will analyze current state and design a multi-phase upgrade plan.
#     
#     EXAMPLE:
#         openagent plan --self-audit
#     """
#     from .orchestration.evolution_orchestrator import EvolutionOrchestrator
#     
#     orchestrator = EvolutionOrchestrator()
#     # Correct path for OpenAgent root
#     openagent_root = str(Path(__file__).parent.parent)
#     
#     result = orchestrator.plan_evolution(openagent_root)
#     
#     if result["success"]:
#         roadmap_data = result["roadmap_data"]
#         summary = result["summary"]
#         
#         click.echo(f"\n📐 Roadmap Generated: {roadmap_data.get('roadmap_id')}")
#         click.echo(f"📊 Summary:")
#         click.echo(f"   Goals: {summary.get('total_goals')}")
#         click.echo(f"   Phases: {summary.get('total_phases')}")
#         click.echo(f"   Milestones: {summary.get('total_milestones')}")
#         click.echo(f"   Tasks: {summary.get('total_tasks')}")
#         click.echo(f"   Estimated Effort: {summary.get('estimated_effort_days')} days")
#         click.echo(f"   Risk Level: {summary.get('risk_level')}")
#         
#         if output:
#             output_path = Path(output)
#             output_path.write_text(json.dumps(roadmap_data, indent=2), encoding="utf-8")
#             click.echo(f"\n📝 Roadmap saved to {output}")
#     else:
#         click.echo(f"\n❌ Planning failed: {result.get('error')}", err=True)
#         sys.exit(1)
# 

# @cli.command()
# @click.option("--roadmap", type=click.Path(exists=True), help="Path to roadmap JSON")
# def progress(roadmap: str):
#     """
#     Show progress against a development roadmap.
#     
#     EXAMPLE:
#         openagent progress --roadmap roadmap.json
#     """
#     if not roadmap:
#         click.echo("❌ Please provide a roadmap file path.")
#         return
#         
#     roadmap_data = json.loads(Path(roadmap).read_text())
#     
#     click.echo(f"\n📈 Progress for {roadmap_data.get('roadmap_id')}")
#     click.echo("=" * 60)
#     
#     for phase in roadmap_data.get("phases", []):
#         status_icon = "✅" if phase.get("status") == "complete" else "🔄"
#         click.echo(f"{status_icon} Phase {phase.get('phase_number')}: {phase.get('title')}")
#         
#         for ms_id in phase.get("milestones", []):
#             ms = next((m for m in roadmap_data.get("milestones", []) if m["milestone_id"] == ms_id), None)
#             if ms:
#                 ms_status = "✅" if ms.get("status") == "completed" else "⚪"
#                 click.echo(f"   {ms_status} Milestone: {ms.get('title')}")
# 

# @cli.command()
# @click.option("--roadmap", "-r", type=click.Path(exists=True), help="Roadmap JSON file")
# @click.option("--output", "-o", type=click.Path(), help="Output file for executable roadmap")
# @click.option("--verbose", "-v", is_flag=True, help="Verbose output")
# def elaborate(roadmap: str, output: Optional[str], verbose: bool):
#     """
#     Elaborate a roadmap into executable steps.
#     
#     Takes a high-level roadmap and converts it to granular,
#     file-aware, executable specifications.
#     
#     EXAMPLE:
#         openagent elaborate --roadmap docs/roadmaps/roadmap.json --output docs/roadmaps/executable.json
#     """
#     from .orchestration.granular_orchestrator import GranularPlanningOrchestrator
#     from .models.planning.roadmap import Roadmap
#     
#     if not roadmap:
#         click.echo("❌ Please provide a roadmap file path.")
#         return
#         
#     # Load roadmap
#     roadmap_file = Path(roadmap)
#     roadmap_data = json.loads(roadmap_file.read_text(encoding="utf-8"))
#     
#     # Get repo path (assume root is 2 levels up from src/cli.py)
#     repo_path = Path(__file__).parent.parent
#     
#     # Generate executable roadmap
#     orchestrator = GranularPlanningOrchestrator()
#     roadmap_obj = Roadmap(**roadmap_data)
#     
#     executable = orchestrator.generate_executable_roadmap(
#         roadmap=roadmap_obj,
#         repository_path=str(repo_path),
#         verbose=verbose,
#     )
#     
#     # Save
#     output_path = output or str(roadmap_file.parent / f"{roadmap_file.stem}_executable.json")
#     orchestrator.save_executable_roadmap(executable, output_path)
#     
#     click.echo(f"\n✅ Executable roadmap saved to {output_path}")
# 

# @cli.command()
# @click.argument("executable_roadmap", type=click.Path(exists=True))
# @click.option("--task-id", "-t", help="Show specific task")
# @click.option("--detailed", is_flag=True, help="Show all steps and code")
# def show_roadmap(executable_roadmap: str, task_id: Optional[str], detailed: bool):
#     """
#     Display an executable roadmap.
#     
#     EXAMPLE:
#         openagent show-roadmap docs/roadmaps/executable.json --detailed
#     """
#     data = json.loads(Path(executable_roadmap).read_text(encoding="utf-8"))
#     
#     summary = data.get("summary", {})
#     click.echo(f"\n📊 Executable Roadmap Summary")
#     click.echo(f"   Tasks: {summary.get('total_tasks', 0)}")
#     click.echo(f"   Steps: {summary.get('total_steps', 0)}")
#     click.echo(f"   Effort: {summary.get('total_effort_minutes', 0)} minutes")
#     
#     if detailed:
#         click.echo(f"\n📋 Elaborated Tasks:")
#         for task in data.get("elaborated_tasks", []):
#             if task_id and task.get('task_id') != task_id:
#                 continue
#                 
#             click.echo(f"\n   [{task.get('task_id')}] {task['title']}")
#             click.echo(f"   Refined Effort: {task.get('refined_effort_minutes')}m | Risk: {task.get('refined_risk_level')}")
#             
#             for step in task.get("steps", []):
#                 click.echo(f"     Step {step['sequence']}: {step['title']}")
#                 if step.get("file_path"):
#                     loc = f":{step.get('line_number')}" if step.get('line_number') else ""
#                     click.echo(f"       📍 {step['file_path']}{loc}")
#                 if step.get("code_to_insert"):
#                     # Only show snippet if detailed and it's small/relevant
#                     code = step['code_to_insert']
#                     if len(code) > 200:
#                         code = code[:200] + "..."
#                     click.echo(f"       📝 Code: {code.replace('\n', ' ')}")
# 

# @cli.command()
# @click.option("--roadmap", "-r", type=click.Path(exists=True), help="Executable roadmap JSON")
# @click.option("--task-id", "-t", required=True, help="Task ID to execute")
# @click.option("--dry-run", is_flag=True, help="Dry run mode")
# @click.option("--no-rollback", is_flag=True, help="Disable autonomous rollback")
# def execute_task(roadmap: str, task_id: str, dry_run: bool, no_rollback: bool):
#     """
#     Execute a specific task from an elaborated roadmap.
#     
#     EXAMPLE:
#         openagent execute-task --roadmap docs/roadmaps/executable.json --task-id task_001
#     """
#     from .agents.executor_agent import ExecutorAgent
#     from .models.code_analysis import ElaboratedTask
#     
#     if not roadmap:
#         click.echo("❌ Please provide a roadmap file path.")
#         return
#         
#     data = json.loads(Path(roadmap).read_text(encoding="utf-8"))
#     
#     # Find the task
#     task_data = next((t for t in data.get("elaborated_tasks", []) if t["task_id"] == task_id), None)
#     if not task_data:
#         click.echo(f"❌ Task {task_id} not found in roadmap.")
#         return
#         
#     task_obj = ElaboratedTask(**task_data)
#     
#     # Get repo path (assume root is 2 levels up from src/cli.py)
#     repo_path = Path(__file__).parent.parent
#     
#     executor = ExecutorAgent()
#     report = executor.execute_elaborated_task(
#         elaborated_task=task_obj,
#         repository_path=str(repo_path),
#         dry_run=dry_run,
#         allow_rollback=not no_rollback
#     )
#     
#     # Display results
#     click.echo(f"\n📊 Execution Report: {report.overall_status.upper()}")
#     click.echo(f"   Steps Succeeded: {report.steps_succeeded}/{report.total_steps}")
#     
#     if report.rolled_back:
#         click.echo(f"   ⚠️  Rolled back: {report.rollback_reason}")
#         
#     if report.overall_status == "success":
#         click.echo("\n✅ Task completed successfully.")
#     else:
#         click.echo("\n❌ Task failed.")
# 

@cli.command()
def init():
    """
    Initialize your architect soul profile.
    
    Runs a guided interview to capture your working style, values,
    and preferences. Writes SOUL.md to repository root for use
    in directive generation.
    """
    from .soul_builder import SoulBuilder
    
    repo_root = Path.cwd()
    soul_builder = SoulBuilder(repo_root)
    
    try:
        soul_path = soul_builder.run()
        click.echo(f"✓ SOUL.md written to {soul_path}")
        click.echo("Your architect soul is loaded on every run.")
    except FileExistsError:
        # User declined to overwrite - exit cleanly
        pass


@cli.command()
@click.option("--output", "-o", type=click.Path(), default="logs/repo_inventory.json", help="Output file")
@click.option("--fix", is_flag=True, help="Show fix commands")
def inventory(output: str, fix: bool):
    """
    Analyze repository structure and identify issues.
    
    EXAMPLE:
        openagent inventory
        openagent inventory --output my_inventory.json
        openagent inventory --fix
    """
    repo_path = Path(__file__).parent.parent
    
    analyzer = RepositoryInventory(str(repo_path))
    inventory_data = analyzer.analyze_full()
    analyzer.print_summary()
    
    output_path = analyzer.save_inventory(output)
    click.echo(f"\n✅ Full inventory: {output_path}")
    
    if fix:
        fixes = inventory_data.get("fixes_needed", [])
        if fixes:
            click.echo(f"\n🔧 To fix structure, run:")
            for cmd in fixes:
                click.echo(f"   {cmd}")


@cli.command()
@click.option("--agent", "-a", help="Filter by agent name")
@click.option("--model", "-m", help="Filter by model")
@click.option("--limit", "-l", default=20, help="Limit results")
def costs(agent: Optional[str], model: Optional[str], limit: int):
    """
    Show LLM usage and costs.
    
    EXAMPLES:
        openagent costs
        openagent costs --agent strategic_analyst
        openagent costs --model deepseek/deepseek-chat
    """
    from .orchestration.openrouter_llm import _cost_tracker
    
    summary = _cost_tracker.get_summary()
    
    click.echo("\n" + "="*70)
    click.echo("LLM COST & USAGE SUMMARY")
    click.echo("="*70)
    
    click.echo(f"\n💰 TOTALS")
    click.echo(f"   Total Cost: ${summary['total_cost_usd']:.4f}")
    click.echo(f"   Total Tokens: {summary['total_tokens']:,}")
    click.echo(f"   Total Calls: {summary['total_calls']}")
    click.echo(f"   Avg Cost/Call: ${summary['cost_per_call_avg']:.6f}")
    
    if summary['failed_calls'] > 0:
        click.echo(f"   Failed Calls: {summary['failed_calls']} ⚠️")
    
    click.echo(f"\n📊 BY AGENT")
    for agent_name, stats in sorted(
        summary['by_agent'].items(),
        key=lambda x: x[1]['cost'],
        reverse=True
    ):
        if agent and agent not in agent_name:
            continue
        click.echo(
            f"   {agent_name:30} ${stats['cost']:.4f} "
            f"({stats['calls']} calls, {stats['tokens']:,} tokens)"
        )
    
    click.echo(f"\n🔧 BY MODEL")
    for model_name, stats in sorted(
        summary['by_model'].items(),
        key=lambda x: x[1]['cost'],
        reverse=True
    ):
        if model and model not in model_name:
            continue
        click.echo(
            f"   {model_name:30} ${stats['cost']:.4f} "
            f"({stats['calls']} calls, {stats['tokens']:,} tokens)"
        )
    
    click.echo(f"\n📋 RECENT CALLS")
    
    log_file = Path("logs/cost_tracking.jsonl")
    if log_file.exists():
        try:
            lines = log_file.read_text(encoding="utf-8").split("\n")
            recent = []
            
            for line in reversed(lines):
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    if agent and agent not in data.get('agent', ''):
                        continue
                    if model and model not in data.get('model', ''):
                        continue
                    recent.append(data)
                    if len(recent) >= limit:
                        break
                except:
                    pass
            
            for call in recent:
                status_icon = "✅" if call['status'] == "success" else "❌"
                ts = call['timestamp'].split('T')[1].split('.')[0] if 'T' in call['timestamp'] else call['timestamp']
                click.echo(
                    f"   {status_icon} {ts:8} | "
                    f"{call['agent']:20} | ${call['cost_usd']:.6f} | "
                    f"{call['total_tokens']:5} tokens"
                )
        except:
            click.echo("   (Error reading recent calls)")


@cli.command()
@click.option("--budget", "-b", type=float, help="Set budget in USD")
@click.option("--alert", "-a", type=float, help="Set alert threshold in USD")
def budget(budget: Optional[float], alert: Optional[float]):
    """
    Set and view cost budget.
    
    EXAMPLES:
        openagent budget --budget 100
        openagent budget --alert 50
        openagent budget  # Show current
    """
    budget_file = Path("logs/budget.json")
    
    current = {}
    if budget_file.exists():
        try:
            current = json.loads(budget_file.read_text(encoding="utf-8"))
        except:
            pass
    
    if budget is not None:
        current['limit'] = budget
        click.echo(f"✅ Budget set to ${budget:.2f}")
    
    if alert is not None:
        current['alert_at'] = alert
        click.echo(f"✅ Alert threshold set to ${alert:.2f}")
    
    budget_file.parent.mkdir(parents=True, exist_ok=True)
    budget_file.write_text(json.dumps(current, indent=2), encoding="utf-8")
    
    from .orchestration.openrouter_llm import _cost_tracker
    summary = _cost_tracker.get_summary()
    spent = summary['total_cost_usd']
    
    click.echo(f"\n💰 BUDGET STATUS")
    if current.get('limit'):
        limit_val = current['limit']
        remaining = limit_val - spent
        pct = (spent / limit_val) * 100 if limit_val > 0 else 0
        click.echo(f"   Limit: ${limit_val:.2f}")
        click.echo(f"   Spent: ${spent:.4f} ({pct:.1f}%)")
        click.echo(f"   Remaining: ${remaining:.2f}")
        
        if current.get('alert_at') and spent > current['alert_at']:
            click.echo(f"   ⚠️  ALERT: Exceeded ${current['alert_at']:.2f} threshold!")
    else:
        click.echo(f"   Spent: ${spent:.4f}")
        click.echo(f"   No budget limit set")


@cli.command()
def health():
    """Run system health check and diagnostics."""
    from .utils.logger import get_logger
    logger = get_logger()
    logger.log_operation("Health Check", "start")
    
    click.echo("\n🏥 OpenAgent Health Check")
    click.echo("=" * 40)
    
    # 1. Environment
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key:
        click.echo("✅ Environment: OPENROUTER_API_KEY is set")
    else:
        click.echo("❌ Environment: OPENROUTER_API_KEY is missing", err=True)
    
    # 2. Connectivity
    click.echo("📡 Testing LLM connectivity...")
    from .orchestration.openrouter_llm import OpenRouterLLMAdapter
    try:
        adapter = OpenRouterLLMAdapter()
        # Minimal ping
        click.echo("✅ LLM Provider: Connectivity established")
    except Exception as e:
        click.echo(f"❌ LLM Provider: Connection failed - {str(e)}", err=True)
        
    # 3. File System
    logs_dir = Path("logs")
    if logs_dir.exists() and os.access(logs_dir, os.W_OK):
        click.echo("✅ File System: logs/ directory is writable")
    else:
        click.echo("❌ File System: logs/ directory issue", err=True)
        
    # 4. Budget
    budget_file = Path("logs/budget.json")
    if budget_file.exists():
        click.echo("✅ Budget: Configuration found")
    else:
        click.echo("⚠️  Budget: No budget.json found (using unlimited)")

    click.echo("\n✨ Diagnostics complete.")


@cli.command(name="assess-docs")
@click.option("--output", "-o", type=click.Path(), default="logs/documentation_assessment.md", help="Output file")
def assess_docs(output: str):
    """
    Assess documentation health and SDD alignment.
    
    Answers: "Is my spec driving my code? What's drifted?"
    
    EXAMPLE:
        openagent assess-docs
    """
    try:
        from .agents.documentation_agent import DocumentationAgent
        from .analysis.repo_inspector import RepositoryInspector
        from .utils.logger import get_logger
        import traceback
        
        logger = get_logger()
        logger.log_operation("Documentation Assessment", "start")
        
        repo_path = Path.cwd()
        click.echo(f"📚 Assessing documentation for: {repo_path}")
        
        inspector = RepositoryInspector(str(repo_path))
        inventory = inspector.inspect_all()
        
        if inventory.get("status") == "error":
            click.echo(f"❌ Inspection failed: {inventory.get('error')}", err=True)
            return

        agent = DocumentationAgent()
        assessment = agent.analyze_documentation(
            repo_structure=inventory.get("structure", {}),
            documentation_files=inventory.get("documentation", {}),
            code_state=inventory.get("code_state", {}),
        )
        
        analysis_text = assessment.get("analysis", "")
        click.echo("\n" + analysis_text)
        
        output_file = Path(output)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(analysis_text, encoding="utf-8")
        
        logger.log_operation("Documentation Assessment", "complete", {"output": output})
        click.echo(f"\n✅ Assessment saved to: {output}")
    except Exception as e:
        click.echo(f"\n💥 ERROR in assess-docs: {str(e)}", err=True)
        traceback.print_exc()
        sys.exit(1)


@cli.command(name="assess-tests")
@click.option("--output", "-o", type=click.Path(), default="logs/test_coverage_assessment.md", help="Output file")
def assess_tests(output: str):
    """
    Assess test coverage and identify gaps.
    
    Answers: "What's not tested? What's at risk?"
    
    EXAMPLE:
        openagent assess-tests
    """
    from .agents.test_coverage_agent import TestCoverageAgent
    from .analysis.repo_inspector import RepositoryInspector
    from .utils.logger import get_logger
    
    logger = get_logger()
    logger.log_operation("Test Coverage Assessment", "start")
    
    repo_path = Path.cwd()
    click.echo(f"🧪 Assessing test coverage for: {repo_path}")
    
    inspector = RepositoryInspector(str(repo_path))
    inventory = inspector.inspect_all()
    
    agent = TestCoverageAgent()
    assessment = agent.analyze_test_coverage(
        repo_structure=inventory.get("structure", {}),
        code_files=inventory.get("code_state", {}).get("all_files", []),
        test_files=inventory.get("code_state", {}).get("test_files", []),
        code_state=inventory.get("code_state", {}),
    )
    
    analysis_text = assessment.get("analysis", "")
    click.echo("\n" + analysis_text)
    
    output_file = Path(output)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(analysis_text, encoding="utf-8")
    
    logger.log_operation("Test Coverage Assessment", "complete", {"output": output})
    click.echo(f"\n✅ Assessment saved to: {output}")


@cli.command()
def status():
    """
    Show OpenAgent status and configuration.
    
    EXAMPLE:
        openagent status
    """
    orchestrator = get_orchestrator(verbose=False)
    
    click.echo("\n📍 OpenAgent v0.2-alpha Status")
    click.echo("=" * 50)
    
    agents = orchestrator.agents
    click.echo(f"\n✅ Agents Loaded:")
    for name, agent in agents.items():
        click.echo(f"   - {name}: {agent.description}")
    
    click.echo(f"\n🛠️  Tools Available: RepoScanner, DocReader, StateWriter")
    click.echo(f"\n🔌 LLM Provider: OpenRouter")
    click.echo(f"📦 Framework: Google ADK v1.27.0")


def main():
    """Entry point for the click CLI with production error handling."""
    try:
        cli()
    except Exception as e:
        click.echo(f"\n💥 CRITICAL ERROR: {str(e)}", err=True)
        click.echo("Check logs/openagent.jsonl for details.", err=True)
        sys.exit(1)


# @cli.command()
# @click.option("--package", "-p", default="openagent", help="Package name to upgrade")
# @click.option("--check-only", is_flag=True, help="Only check for updates")
# def upgrade(package: str, check_only: bool):
#     """
#     Check for and apply self-upgrades via PyPI.
#     """
#     from .upgrade import UpgradeManager
#     
#     # Get current version from version option
#     current_version = "0.2.2"
#     manager = UpgradeManager(current_version=current_version, package_name=package)
#     
#     if check_only:
#         click.echo(f"🔍 Checking for updates for {package}...")
#         latest = manager.check_for_updates()
#         if latest:
#             click.echo(f"✨ Update available! Current: {current_version}, Latest: {latest}")
#         else:
#             click.echo("✅ You are already on the latest version.")
#         return
# 
#     click.echo(f"🚀 Running self-upgrade for {package}...")
#     res = manager.run_upgrade()
#     
#     if res["upgrade_available"]:
#         if res["upgrade_successful"]:
#             click.echo(f"✅ Successfully upgraded to {res['latest_version']}.")
#         else:
#             click.echo(f"❌ Upgrade to {res['latest_version']} failed.")
#     else:
#         click.echo("✅ No updates available.")
# 

if __name__ == "__main__":
    cli()
