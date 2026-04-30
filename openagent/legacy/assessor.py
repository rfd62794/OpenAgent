import json
import os
import requests
from typing import Dict, Any
from openagent.legacy.models import AssessmentResult
from openagent.legacy.model_router import ModelRouter
from rich.console import Console

console = Console()

class StateAssessor:
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.router = ModelRouter()

    def assess(self, scan_result: Dict[str, Any], doc_result: Dict[str, Any]) -> AssessmentResult:
        repo_name = os.path.basename((scan_result.get('repo_path') or '').rstrip("/\\"))
        file_tree = scan_result.get('file_tree', [])
        file_tree_summary = "\n".join(file_tree)
        ast_dict = scan_result.get('ast', {})
        ast_summary = str(ast_dict)
        if len(ast_summary) > 3000:
            ast_summary = ast_summary[:3000] + f"\n... (truncated, {len(ast_dict)} items total)"

        tests = scan_result.get('tests', [])
        if len(tests) > 50:
            test_summary = "\n".join(tests[:50]) + f"\n... (truncated, {len(tests)} items total)"
        else:
            test_summary = "\n".join(tests)
        
        current_md = doc_result.get('current_md', {})
        phase = current_md.get('phase', 'unknown')
        what_is_built = current_md.get('what_is_built', '')
        what_is_next = current_md.get('what_is_next', '')
        open_questions = current_md.get('open_questions', '')
        recent_decisions = current_md.get('recent_decisions', '')
        invariants = "0 failing, 0 skipped. Scope strictly enforced."

        prompt = f"""SYSTEM: You are a senior software architect analyzing a repository.
Extract the primary Goal and Why before listing files or modules.
A correct goal statement is worth more than a complete file list.

CRITICAL OUTPUT RULES — VIOLATIONS WILL CAUSE SYSTEM FAILURE:
- Output ONLY ASCII characters. No Unicode. No Chinese. No Greek. No Cyrillic. No special characters.
- Output ONLY valid JSON. No markdown. No explanation. No code blocks.
- Every string value must use double quotes. No single quotes. No unquoted text.
- files_in_scope must be a JSON array of plain ASCII filename strings only.
- If you cannot produce valid JSON, output: {{"error": "generation_failed"}}

Return ONLY valid JSON with exactly these keys and no others:
{{
  "repo_name": "string",
  "phase_current": "string",
  "what_is_built": "string — 2-3 sentences max",
  "what_is_stubbed": ["list of string"],
  "test_floor": {{
    "passing": 0,
    "failing": 0,
    "skipped": 0,
    "ok": true
  }},
  "open_questions": ["list of string"],
  "recent_decisions": ["list of string"],
  "files_in_scope": ["list of short ASCII filename strings only — no paths, no nested objects"],
  "complexity_flags": ["list of string — empty if none"],
  "doc_gaps": ["list of string — empty if none"]
}}
No other keys. No nesting beyond what is shown above. No preamble. No explanation.

EXAMPLE JSON OUTPUT:
{{
  "repo_name": "OpenAgent",
  "phase_current": "Phase 2: Live Assessment",
  "what_is_built": "Scaffolding is complete.",
  "what_is_stubbed": ["test_cli.py"],
  "test_floor": {{"passing": 36, "failing": 0, "skipped": 0, "ok": true}},
  "open_questions": ["How do we handle mid-refactor?"],
  "recent_decisions": ["ADR-001: Python"],
  "files_in_scope": ["assessor.py", "writer.py"],
  "complexity_flags": [],
  "doc_gaps": []
}}

USER:
Repository: {repo_name}

FILE TREE (truncated to 60 files):
{file_tree_summary}

PYTHON MODULES DETECTED:
{ast_summary}

TEST COLLECTION:
{test_summary}

CURRENT STATE (from current.md):
Phase: {phase}
What is built: {what_is_built}
What is next: {what_is_next}
Open questions: {open_questions}
Recent decisions: {recent_decisions}

AGENT CONTRACT INVARIANTS:
{invariants}

Produce AssessmentResult JSON now."""

        model = self.router.get_model('inventory')
        api_key = os.getenv("OPENROUTER_API_KEY", "")
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "temperature": 0.0,
            "top_p": 0.9,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        resp = requests.post(f"{self.router.base_url}/chat/completions", json=payload, headers=headers)
        resp.raise_for_status()
        
        raw_output = resp.json()['choices'][0]['message']['content']
        console.print("[dim]--- RAW MODEL VERBOSE ---[/dim]")
        console.print(raw_output)
        console.print("[dim]-------------------------[/dim]")
        assessment = self.parse_assessment_response(raw_output)
        
        if self.verbose:
            console.print('[dim]--- Assessment Result ---[/dim]')
            console.print_json(json.dumps(assessment, indent=2))
            console.print('[dim]--- End Assessment ---[/dim]')
            
        return assessment

    def parse_assessment_response(self, raw: str) -> AssessmentResult:
        import re
        import ast

        # 1. Try to extract JSON block using regex if markdown formatted
        pattern = re.compile(r'```(?:json)?\s*(.*?)\s*```', re.DOTALL)
        match = pattern.search(raw)
        clean = match.group(1) if match else raw.strip()
        
        # 2. Try standard JSON decode
        try:
            data = json.loads(clean)
        except json.JSONDecodeError:
            # 3. Fallback: string might have bad unescaped characters or trailing commas. 
            # Try python's literal_eval.
            try:
                # Replace true/false/null with Python equivalents before eval
                py_clean = re.sub(r'\btrue\b', 'True', clean)
                py_clean = re.sub(r'\bfalse\b', 'False', py_clean)
                py_clean = re.sub(r'\bnull\b', 'None', py_clean)
                data = ast.literal_eval(py_clean)
            except Exception as e:
                # If both fail, raise the original json error for transparency
                console.print(f"[red]Failed to parse JSON. Raw block was:[/red]\n{clean}")
                raise ValueError(f"Could not parse AssessmentResult: {e}")

        required = ['repo_name','phase_current','what_is_built','what_is_stubbed',
                    'test_floor','open_questions','recent_decisions',
                    'files_in_scope','complexity_flags','doc_gaps']
        missing = [k for k in required if k not in data]
        if missing:
            raise ValueError(f'AssessmentResult missing keys: {missing}')
            
        tf = data['test_floor']
        tf['ok'] = tf.get('failing', 1) == 0 and tf.get('skipped', 1) == 0
        return data  # type: ignore
