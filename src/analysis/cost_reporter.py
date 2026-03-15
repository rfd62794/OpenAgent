"""
Generate cost analysis reports.
"""

from pathlib import Path
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List


class CostReporter:
    """Analyzes and reports on LLM costs"""
    
    def __init__(self, log_file: str = "logs/cost_tracking.jsonl"):
        self.log_file = Path(log_file)
    
    def generate_report(
        self,
        days: int = 7,
        output_file: Optional[str] = None,
    ) -> str:
        """Generate cost report for last N days"""
        
        if not self.log_file.exists():
            return "No cost data available yet."
        
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        # Parse logs
        calls = []
        try:
            for line in self.log_file.read_text(encoding="utf-8").split("\n"):
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    timestamp = datetime.fromisoformat(data['timestamp'])
                    if timestamp > cutoff:
                        calls.append(data)
                except:
                    pass
        except:
            return "Error reading cost logs."
        
        if not calls:
            return f"No cost data found for the last {days} days."
        
        # Generate report
        report = f"# OpenAgent Cost Report (Last {days} days)\n\n"
        report += f"Generated at: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC\n\n"
        
        total_cost = sum(c.get('cost_usd', 0) for c in calls if c['status'] == 'success')
        total_tokens = sum(c.get('total_tokens', 0) for c in calls if c['status'] == 'success')
        failed_calls = len([c for c in calls if c['status'] != 'success'])
        
        report += "## 💰 Executive Summary\n\n"
        report += f"- **Total Cost**: ${total_cost:.4f}\n"
        report += f"- **Total Tokens**: {total_tokens:,}\n"
        report += f"- **Successful Calls**: {len(calls) - failed_calls}\n"
        if failed_calls:
            report += f"- **Failed Calls**: {failed_calls} ⚠️\n"
        report += f"- **Average Cost/Call**: ${total_cost / max(len(calls) - failed_calls, 1):.6f}\n\n"
        
        # By agent
        report += "## 🤖 Cost by Agent\n\n"
        by_agent = {}
        for call in calls:
            if call['status'] != 'success':
                continue
            agent = call.get('agent', 'unknown')
            if agent not in by_agent:
                by_agent[agent] = {'cost': 0, 'calls': 0, 'tokens': 0}
            by_agent[agent]['cost'] += call.get('cost_usd', 0)
            by_agent[agent]['calls'] += 1
            by_agent[agent]['tokens'] += call.get('total_tokens', 0)
        
        report += "| Agent | Calls | Tokens | Cost (USD) |\n"
        report += "|-------|-------|--------|------------|\n"
        for agent, stats in sorted(by_agent.items(), key=lambda x: x[1]['cost'], reverse=True):
            report += f"| {agent} | {stats['calls']} | {stats['tokens']:,} | ${stats['cost']:.4f} |\n"
        report += "\n"
        
        # By model
        report += "## 🧠 Cost by Model\n\n"
        by_model = {}
        for call in calls:
            if call['status'] != 'success':
                continue
            model = call.get('model', 'unknown')
            if model not in by_model:
                by_model[model] = {'cost': 0, 'calls': 0, 'tokens': 0}
            by_model[model]['cost'] += call.get('cost_usd', 0)
            by_model[model]['calls'] += 1
            by_model[model]['tokens'] += call.get('total_tokens', 0)
            
        report += "| Model | Calls | Tokens | Cost (USD) |\n"
        report += "|-------|-------|--------|------------|\n"
        for model, stats in sorted(by_model.items(), key=lambda x: x[1]['cost'], reverse=True):
            report += f"| {model} | {stats['calls']} | {stats['tokens']:,} | ${stats['cost']:.4f} |\n"
        report += "\n"
        
        if output_file:
            try:
                Path(output_file).write_text(report, encoding="utf-8")
            except:
                pass
        
        return report
