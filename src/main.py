"""
OpenAgent Main Entry Point

Orchestrates the autonomous evolution system.
"""

import sys
from pathlib import Path
from src.orchestration.full_loop_orchestrator import FullLoopOrchestrator


def main():
    """Main entry point for autonomous evolution"""
    print("\n" + "="*60)
    print("🚀 OPENAGENT AUTONOMOUS EVOLUTION")
    print("="*60)
    
    # Initialize orchestrator
    orchestrator = FullLoopOrchestrator(verbose=True)
    
    # Get repository root
    repo_path = str(Path(__file__).parent.parent)
    
    try:
        # Run one evolution cycle by default
        summary = orchestrator.evolve_autonomous(
            repository_path=repo_path,
            max_cycles=1,
        )
        
        print("\n" + "="*60)
        print("✅ Evolution Cycle Complete")
        print("="*60)
        
        return 0
    except Exception as e:
        print(f"\n❌ Evolution failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
