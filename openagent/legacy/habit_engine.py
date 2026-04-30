from datetime import date
from typing import Optional
import json

from openagent.legacy.model_router import ModelRouter
from openagent.legacy.habit_store import HabitStore

def compute_weight(run_date: str, today: Optional[date] = None) -> float:
    """
    Compute decay weight for a directive history entry.
    run_date: YYYY-MM-DD string
    Returns float in [0.0, 1.0]. Returns 0.0 if age >= 30 days.
    """
    if today is None:
        today = date.today()
    
    try:
        entry_date = date.fromisoformat(run_date)
    except ValueError:
        return 0.0
        
    age_days = (today - entry_date).days
    
    # Do not weight negative dates (future dates)
    if age_days < 0:
        return 0.0
        
    return max(0.0, 1.0 - (age_days / 30.0))

class HabitEngine:
    def __init__(self, store: HabitStore, router: ModelRouter) -> None:
        self.store = store
        self.router = router

    def build_summary(self, weighted_runs: list[tuple[dict, float]], current_habits: str) -> str:
        if not weighted_runs:
            return ""
            
        total_weighted = sum(w for _, w in weighted_runs)
        
        # Calculate stats
        intent_counts = {}
        files_counts = {}
        weighted_clean = 0.0
        total_test_floor_weighted = 0.0
        repos = set()
        
        for entry, weight in weighted_runs:
            intent = entry.get('intent', '')
            if intent:
                intent_counts[intent] = intent_counts.get(intent, 0) + weight
                
            for f in entry.get('files_in_scope', []):
                files_counts[f] = files_counts.get(f, 0) + weight
                
            if entry.get('scope_clean', False):
                weighted_clean += weight
                
            test_floor = entry.get('test_floor', 0)
            if isinstance(test_floor, int):
                total_test_floor_weighted += test_floor * weight
                
            repo = entry.get('repo', '')
            if repo:
                repos.add(repo)
                
        # Sort and get top 5
        top_intents = sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        top_files = sorted(files_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        clean_rate = (weighted_clean / total_weighted * 100) if total_weighted > 0 else 0
        avg_test_floor = (total_test_floor_weighted / total_weighted) if total_weighted > 0 else 0
        
        top_intents_str = ", ".join(f"{k} ({v:.1f})" for k, v in top_intents)
        top_files_str = ", ".join(f"{k} ({v:.1f})" for k, v in top_files)
        repos_str = ", ".join(sorted(list(repos)))
        
        summary = f"""RECENT DIRECTIVE PATTERNS (last 30 days, {len(weighted_runs)} runs):
- Most common intent keywords: {top_intents_str}
- Most common files in scope: {top_files_str}
- Scope clean rate: {clean_rate:.0f}%
- Average test floor: {avg_test_floor:.1f}
- Repos targeted: {repos_str}

CURRENT habits.md:
{current_habits}

Propose ONLY additions or modifications to habits.md that are
supported by the pattern data above. Output a unified diff format.
If no changes are warranted, output: NO_CHANGES"""
        return summary

    def infer(self, today: Optional[date] = None) -> Optional[str]:
        try:
            history = self.store.load_history()
            
            # Filter and weight runs
            weighted_runs = []
            for entry in history:
                w = compute_weight(entry.get('date', ''), today)
                if w > 0.0:
                    weighted_runs.append((entry, w))
                    
            if len(weighted_runs) < 3:
                return None
                
            current_habits = self.store.read_habits()
            summary = self.build_summary(weighted_runs, current_habits)
            
            model = self.router.get_model('inventory')
            
            import os
            import requests
            api_key = os.getenv("OPENROUTER_API_KEY", "")
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model,
                "messages": [
                    {"role": "user", "content": summary}
                ]
            }
            
            resp = requests.post(f"{self.router.base_url}/chat/completions", json=payload, headers=headers)
            resp.raise_for_status()
            
            content = resp.json()['choices'][0]['message']['content'].strip()
            if content == 'NO_CHANGES':
                return None
            return content
            
        except Exception as e:
            # Silent failure as per requirement
            return None
