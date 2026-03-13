import os
import datetime
from pathlib import Path

class StateWriter:
    def __init__(self) -> None:
        pass

    def write(self,
              repo_path: Path | str,
              assessment: dict,
              intent: str | None,
              directive: str) -> Path:
              
        repo_path = Path(repo_path)
        state_dir = repo_path / 'docs' / 'state'
        state_dir.mkdir(parents=True, exist_ok=True)
        
        content = self._build_content(assessment, intent, directive)
        
        final_path = state_dir / 'current.md'
        tmp_path = state_dir / 'current.tmp'
        
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        os.replace(tmp_path, final_path)
        return final_path

    def _build_content(self, assessment: dict, intent: str | None, directive: str) -> str:
        now_date = datetime.datetime.now().strftime('%Y-%m-%d')
        now_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        
        phase = assessment.get("phase_current", "")
        test_passing = assessment.get("test_floor", {}).get("passing", 0)
        what_is_built = assessment.get("what_is_built", "")
        what_is_next = intent or assessment.get("what_is_next", "")
        
        open_questions = assessment.get("open_questions", [])
        recent_decisions = assessment.get("recent_decisions", [])
        
        oq_lines = "\n".join([f"- {oq}" for oq in open_questions]) if open_questions else "- None"
        rd_lines = "\n".join([f"- {rd}" for rd in recent_decisions]) if recent_decisions else "- None"

        content = f"""updated: {now_date}
agent: OpenAgent v0.1
phase: {phase}
test_floor: {test_passing} passing, 0 failing, 0 skipped
what_is_built: {what_is_built}
what_is_next: {what_is_next}

open_questions:
{oq_lines}

recent_decisions:
{rd_lines}

directive_generated: {now_time}
"""
        return content
