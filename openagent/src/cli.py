"""
CLI Entry Point: Command-line interface for OpenAgent v0.2.

This is the main entry point for all OpenAgent operations.
Uses relative imports to maintain package integrity.
"""

import sys
import json
from pathlib import Path
from typing import Optional

import click
from dotenv import load_dotenv, find_dotenv

from .orchestration.orchestrator import get_orchestrator


@click.group()
@click.version_option("0.2-alpha")
def cli():
    """OpenAgent v0.2: Spec-Driven Development Framework"""
    # Load environment variables from .env if present
    load_dotenv(find_dotenv())


@cli.command()
@click.argument("repository_path", type=click.Path(exists=True))
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
@click.option("--output", "-o", type=click.Path(), help="Save results to file")
def audit(repository_path: str, verbose: bool, output: Optional[str]):
    """
    Audit a repository for spec compliance and drift.
    
    EXAMPLE:
        openagent audit /path/to/repo
    """
    orchestrator = get_orchestrator(verbose=verbose)
    
    result = orchestrator.audit_repository(repository_path)
    
    if output:
        output_path = Path(output)
        output_path.write_text(
            json.dumps(result.model_dump(), indent=2, default=str),
            encoding="utf-8"
        )
        click.echo(f"\n📝 Results saved to {output}")


@cli.command(name="self-audit")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
@click.option("--output", "-o", type=click.Path(), help="Save results to file")
def self_audit(verbose: bool, output: Optional[str]):
    """
    Audit OpenAgent's own architecture and plan v0.3.
    
    This is the self-governance workflow.
    
    EXAMPLE:
        openagent self-audit
    """
    orchestrator = get_orchestrator(verbose=verbose)
    
    result = orchestrator.self_governance_workflow()
    
    if result["success"]:
        self_audit_result = result["self_audit_result"]
        click.echo(f"\n📊 Framework Health: {self_audit_result.framework_health}")
        click.echo(f"📈 v0.3 Readiness: {self_audit_result.readiness_for_v03}")
        
        if self_audit_result.v03_recommended_features:
            click.echo("\n🚀 Recommended v0.3 Features:")
            for i, feature in enumerate(self_audit_result.v03_recommended_features, 1):
                click.echo(f"   {i}. {feature}")
        
        if output:
            output_path = Path(output)
            output_path.write_text(
                json.dumps(self_audit_result.model_dump(), indent=2, default=str),
                encoding="utf-8"
            )
            click.echo(f"\n📝 Results saved to {output}")
    else:
        click.echo(f"\n❌ Self-audit failed: {result['error']}", err=True)
        sys.exit(1)


@cli.command(name="full-workflow")
@click.argument("repository_path", type=click.Path(exists=True))
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
@click.option("--output", "-o", type=click.Path(), help="Save results to file")
def full_workflow(repository_path: str, verbose: bool, output: Optional[str]):
    """
    Execute the full workflow: Audit → Analyze → Directive.
    
    EXAMPLE:
        openagent full-workflow /path/to/repo
    """
    orchestrator = get_orchestrator(verbose=verbose)
    
    result = orchestrator.full_workflow(repository_path)
    
    if result["success"]:
        assessment = result["assessment"]
        directive = result["directive"]
        
        click.echo(f"\n📊 Assessment Status: {assessment.overall_status}")
        click.echo(f"📋 Directive: {directive.title}")
        
        if output:
            output_path = Path(output)
            output_data = {
                "assessment": assessment.model_dump(),
                "directive": directive.model_dump(),
                "timestamp": result["timestamp"],
            }
            output_path.write_text(
                json.dumps(output_data, indent=2, default=str),
                encoding="utf-8"
            )
            click.echo(f"\n📝 Results saved to {output}")
    else:
        click.echo(f"\n❌ Workflow failed: {result['error']}", err=True)
        sys.exit(1)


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
    """Entry point for the click CLI."""
    cli()


if __name__ == "__main__":
    main()
