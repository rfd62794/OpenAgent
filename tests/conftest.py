import os
import sys
from pathlib import Path

# Add src to Python path for all tests
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

# Fix relative imports for CLI testing
sys.path.insert(0, str(Path(__file__).parent.parent))

def check_command_status():
    pass
