# test_imports.py (at C:\Github\OpenAgent\test_imports.py)

import sys
from pathlib import Path

# Add current directory to path just in case
sys.path.append(str(Path.cwd()))

try:
    from src.agents.base_agent import BaseAgent
    from src.models.directive import Directive
    from src.orchestration.agent_factory import get_agents
    from src.analysis.repo_inventory import RepositoryInventory
    print("✅ All imports work!")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    sys.exit(1)
