import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path.cwd()))

try:
    from src.agents.directive_generator_agent import DirectiveGeneratorAgent
    agent = DirectiveGeneratorAgent()
    print("✅ DirectiveGeneratorAgent instantiated successfully!")
except TypeError as e:
    print(f"❌ TypeError: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
