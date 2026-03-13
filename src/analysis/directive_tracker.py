"""
Tracks directive execution and results.
Enables feedback loop between planning and execution.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum


class DirectiveStatus(str, Enum):
    """Status of a directive execution"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class DirectiveRecord:
    """Record of a directive execution"""
    
    def __init__(
        self,
        directive_id: str,
        directive_number: int,
        title: str,
        objective: str,
        status: DirectiveStatus = DirectiveStatus.PENDING,
    ):
        self.directive_id = directive_id
        self.directive_number = directive_number
        self.title = title
        self.objective = objective
        self.status = status
        self.created_at = datetime.utcnow()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.files_created: List[str] = []
        self.files_modified: List[str] = []
        self.errors: List[str] = []
        self.results: Dict[str, Any] = {}
    
    def start(self):
        """Mark directive as started"""
        self.status = DirectiveStatus.IN_PROGRESS
        self.started_at = datetime.utcnow()
    
    def complete(self, files_created=None, files_modified=None, results=None):
        """Mark directive as completed"""
        self.status = DirectiveStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        if files_created:
            self.files_created = files_created
        if files_modified:
            self.files_modified = files_modified
        if results:
            self.results = results
    
    def fail(self, error: str):
        """Mark directive as failed"""
        self.status = DirectiveStatus.FAILED
        self.completed_at = datetime.utcnow()
        self.errors.append(error)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "directive_id": self.directive_id,
            "directive_number": self.directive_number,
            "title": self.title,
            "objective": self.objective,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "files_created": self.files_created,
            "files_modified": self.files_modified,
            "errors": self.errors,
            "results": self.results,
        }


class DirectiveTracker:
    """Tracks all directives and their execution"""
    
    def __init__(self, tracking_dir: str = "logs/directives"):
        self.tracking_dir = Path(tracking_dir)
        self.tracking_dir.mkdir(parents=True, exist_ok=True)
        self.directives: List[DirectiveRecord] = []
        self.load_history()
    
    def load_history(self):
        """Load directive history from disk"""
        history_file = self.tracking_dir / "directive_history.jsonl"
        if history_file.exists():
            for line in history_file.read_text().split("\n"):
                if line.strip():
                    try:
                        data = json.loads(line)
                        # Reconstruct DirectiveRecord
                        record = DirectiveRecord(
                            directive_id=data["directive_id"],
                            directive_number=data["directive_number"],
                            title=data["title"],
                            objective=data["objective"],
                            status=DirectiveStatus(data["status"]),
                        )
                        # Restore timestamps
                        if data.get("created_at"):
                            record.created_at = datetime.fromisoformat(data["created_at"])
                        if data.get("started_at"):
                            record.started_at = datetime.fromisoformat(data["started_at"])
                        if data.get("completed_at"):
                            record.completed_at = datetime.fromisoformat(data["completed_at"])
                        
                        record.files_created = data.get("files_created", [])
                        record.files_modified = data.get("files_modified", [])
                        record.errors = data.get("errors", [])
                        record.results = data.get("results", {})
                        
                        self.directives.append(record)
                    except Exception:
                        continue
    
    def add_directive(
        self,
        directive_number: int,
        title: str,
        objective: str,
    ) -> DirectiveRecord:
        """Add a new directive"""
        directive_id = f"directive_{directive_number}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        record = DirectiveRecord(
            directive_id=directive_id,
            directive_number=directive_number,
            title=title,
            objective=objective,
        )
        self.directives.append(record)
        self.save_record(record)
        return record
    
    def save_record(self, record: DirectiveRecord):
        """Save directive record"""
        history_file = self.tracking_dir / "directive_history.jsonl"
        with open(history_file, "a") as f:
            f.write(json.dumps(record.to_dict()) + "\n")
    
    def get_status_report(self) -> Dict[str, Any]:
        """Get status of all directives"""
        return {
            "total_directives": len(self.directives),
            "completed": len([d for d in self.directives if d.status == DirectiveStatus.COMPLETED]),
            "failed": len([d for d in self.directives if d.status == DirectiveStatus.FAILED]),
            "in_progress": len([d for d in self.directives if d.status == DirectiveStatus.IN_PROGRESS]),
            "pending": len([d for d in self.directives if d.status == DirectiveStatus.PENDING]),
            "directives": [d.to_dict() for d in self.directives[-10:]],  # Last 10
        }
    
    def generate_feedback_report(self) -> str:
        """Generate report for OpenAgent to read"""
        report = "# Directive Execution Feedback Report\n\n"
        
        if not self.directives:
            report += "No directives executed yet.\n"
            return report

        for directive in self.directives[-5:]:  # Last 5
            report += f"## Directive {directive.directive_number}: {directive.title}\n"
            report += f"Status: {directive.status.value}\n"
            
            if directive.status == DirectiveStatus.COMPLETED:
                report += f"✅ Completed successfully\n"
                if directive.files_created:
                    report += f"Created: {', '.join(directive.files_created)}\n"
                if directive.files_modified:
                    report += f"Modified: {', '.join(directive.files_modified)}\n"
            
            elif directive.status == DirectiveStatus.FAILED:
                report += f"❌ Failed\n"
                for error in directive.errors:
                    report += f"Error: {error}\n"
            
            report += "\n"
        
        return report
