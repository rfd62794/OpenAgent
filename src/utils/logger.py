"""
Centralized logging for OpenAgent phases.
All agents write to shared log system.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, Optional

class OpenAgentLogger:
    """Centralized logger for all phases"""
    
    def __init__(self, output_dir: str = "logs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Setup file logging
        self.log_file = self.output_dir / f"evolution_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        self.logger = logging.getLogger("openagent")
        self.logger.setLevel(logging.DEBUG)
        
        # Avoid adding duplicate handlers if get_logger is called multiple times
        if not self.logger.handlers:
            handler = logging.FileHandler(self.log_file)
            handler.setLevel(logging.DEBUG)
            
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            
            # Also add a stream handler for console output if needed, 
            # but CLI usually handles click.echo, so keeping it file-only for now
    
    def phase_start(self, phase_name: str, cycle_num: int):
        """Log phase start"""
        self.logger.info(f"[Cycle {cycle_num}] {phase_name} START")
    
    def phase_end(self, phase_name: str, cycle_num: int, status: str):
        """Log phase end"""
        self.logger.info(f"[Cycle {cycle_num}] {phase_name} END - {status}")
    
    def step(self, step_id: str, message: str, level: str = "info"):
        """Log a step"""
        getattr(self.logger, level)(f"[{step_id}] {message}")
    
    def save_artifact(self, name: str, data: Any, cycle_num: int):
        """Save artifact (assessment, roadmap, elaboration, execution report)"""
        artifact_file = self.output_dir / f"cycle_{cycle_num}_{name}.json"
        artifact_file.write_text(json.dumps(data, indent=2, default=str))
        self.logger.info(f"Saved artifact: {artifact_file}")
        return str(artifact_file)
    
    def get_log_file(self) -> str:
        """Return path to current log file"""
        return str(self.log_file)
    
    def log_with_cost(self, level: str, message: str, cost_context: Optional[Dict] = None):
        """Log with cost information"""
        
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
        }
        
        if cost_context:
            entry.update(cost_context)
        
        # We can also write to a separate structured JSON log for easier parsing
        structured_log = self.output_dir / "structured_evolution.jsonl"
        try:
            with open(structured_log, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except:
            pass
            
        # Also log to standard logger
        getattr(self.logger, level.lower())(message + (f" | Cost: {json.dumps(cost_context)}" if cost_context else ""))

# Global logger instance
_logger: Optional[OpenAgentLogger] = None

def get_logger(output_dir: str = "logs") -> OpenAgentLogger:
    """Get or create global logger"""
    global _logger
    if _logger is None:
        _logger = OpenAgentLogger(output_dir)
    return _logger
