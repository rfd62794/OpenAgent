import json
import os
from pathlib import Path
from loguru import logger

class HabitStore:
    def __init__(self, memory_dir: Path) -> None:
        self.memory_dir = memory_dir
        self.global_dir = self.memory_dir / 'global'
        self.global_dir.mkdir(parents=True, exist_ok=True)
        self.history_path = self.global_dir / 'directive_history.jsonl'
        self.habits_path = self.global_dir / 'habits.md'

    def append_run(self, entry: dict) -> None:
        """Appends one JSON line to directive_history.jsonl."""
        required_keys = {"date", "repo", "intent", "phase", "files_in_scope", "test_floor", "scope_clean"}
        if not required_keys.issubset(entry.keys()):
            logger.warning(f"HabitStore: Missing keys in entry append: {required_keys - set(entry.keys())}")
            
        with open(self.history_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + '\n')

    def load_history(self) -> list[dict]:
        """Reads all lines from directive_history.jsonl, skipping malformed lines."""
        if not self.history_path.exists():
            return []
            
        history = []
        with open(self.history_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    history.append(entry)
                except json.JSONDecodeError as e:
                    logger.warning(f"HabitStore: Skipped malformed JSON line: {e}")
                    
        # Sort by date ascending
        history.sort(key=lambda x: x.get('date', ''))
        return history

    def read_habits(self) -> str:
        """Returns current habits.md as raw string, or empty string if it doesn't exist."""
        if not self.habits_path.exists():
            return ""
        with open(self.habits_path, 'r', encoding='utf-8') as f:
            return f.read()

    def write_habits(self, content: str) -> None:
        """Atomically writes content to habits.md."""
        if not content:
            raise ValueError("Cannot write empty string to habits.md")
            
        tmp_path = self.habits_path.with_suffix('.md.tmp')
        with open(tmp_path, 'w', encoding='utf-8') as f:
            f.write(content)
        os.replace(tmp_path, self.habits_path)
