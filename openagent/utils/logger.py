"""
Centralized structured logging for OpenAgent operations.
Provides full observability into every phase, agent call, and system operation.
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, Optional

class OpenAgentLogger:
    """Production-grade structured logger for all OpenAgent phases."""
    
    def __init__(self, output_dir: str = "logs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Paths for logs
        self.text_log_file = self.output_dir / f"openagent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        self.jsonl_log_file = self.output_dir / "openagent.jsonl"
        
        # Configure standard Python logger
        self.logger = logging.getLogger("openagent")
        self.logger.setLevel(logging.DEBUG)
        
        if not self.logger.handlers:
            # File Handler (Text)
            fh = logging.FileHandler(self.text_log_file)
            fh.setLevel(logging.DEBUG)
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            fh.setFormatter(formatter)
            self.logger.addHandler(fh)
            
            # optional console handler? (keeping file-only for CLI control)
    
    def log_operation(self, operation: str, status: str, details: Optional[Dict[str, Any]] = None):
        """Log a structured operation to JSONL and standard logger."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "operation": operation,
            "status": status,
        }
        if details:
            entry.update(details)
            
        # Write to JSONL
        try:
            with open(self.jsonl_log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            self.logger.error(f"Failed to write structured log: {e}")
            
        # Standard logging
        level = logging.INFO if status in ["success", "start"] else logging.WARNING
        if status == "error": level = logging.ERROR
        
        msg = f"{operation}: {status}"
        if details:
            msg += f" | {json.dumps(details)}"
        self.logger.log(level, msg)

    def phase_start(self, phase_name: str, cycle_num: int):
        """Log phase start with structured tracking."""
        self.log_operation(f"Phase {phase_name}", "start", {"cycle": cycle_num})
    
    def phase_end(self, phase_name: str, cycle_num: int, status: str):
        """Log phase end with structured tracking."""
        self.log_operation(f"Phase {phase_name}", status, {"cycle": cycle_num})
    
    def step(self, step_id: str, message: str, level: str = "info"):
        """Log a step in the evolution loop."""
        self.log_operation(f"Step {step_id}", "update", {"message": message, "level": level})
    
    def save_artifact(self, name: str, data: Any, cycle_num: int):
        """Save artifact and log it as a structured operation."""
        artifact_file = self.output_dir / f"cycle_{cycle_num}_{name}.json"
        try:
            artifact_file.write_text(json.dumps(data, indent=2, default=str))
            self.log_operation("Save Artifact", "success", {
                "name": name, 
                "cycle": cycle_num, 
                "path": str(artifact_file)
            })
            return str(artifact_file)
        except Exception as e:
            self.log_operation("Save Artifact", "error", {"name": name, "error": str(e)})
            raise

    def log_with_cost(self, level: str, message: str, cost_context: Optional[Dict] = None):
        """Compatibility layer for cost-aware logging."""
        details = {"message": message, "level": level}
        if cost_context:
            details.update(cost_context)
        self.log_operation("Cost Analysis", "update", details)

# Global logger instance
_logger: Optional[OpenAgentLogger] = None

def get_logger(output_dir: str = "logs") -> OpenAgentLogger:
    """Get or create global logger"""
    global _logger
    if _logger is None:
        _logger = OpenAgentLogger(output_dir)
    return _logger
