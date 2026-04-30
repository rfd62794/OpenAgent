import os
import requests
from openagent.legacy.models import AssessmentResult
from openagent.legacy.model_router import ModelRouter

class DirectiveWriter:
    def __init__(self):
        self.router = ModelRouter()

    def write(self, assessment: AssessmentResult, intent: str | None, global_habits: dict) -> str:
        intent = intent or assessment.get('what_is_next')
        if not intent:
            raise ValueError('No intent provided and current.md has no what_is_next. '
                             'Run with --intent to specify goal.')
            
        repo_name = assessment.get('repo_name', '')
        phase_current = assessment.get('phase_current', '')
        what_is_built = assessment.get('what_is_built', '')
        what_is_stubbed = assessment.get('what_is_stubbed', [])
        test_floor = assessment.get('test_floor', {})
        open_questions = assessment.get('open_questions', [])
        recent_decisions = assessment.get('recent_decisions', [])
        files_in_scope = assessment.get('files_in_scope', [])
        
        habits_text = global_habits.get('text', '')

        prompt = f"""SYSTEM: You are a senior software architect writing implementation directives
for AI coding agents. You follow strict spec-driven development principles.

DIRECTIVE FORMAT RULES:
1. First item is always a STOP rule: run pytest, report count, stop if failing.
2. Phase context: what was delivered last phase.
3. Explicit file scope: list files that MAY be modified. All others are read-only.
4. Implementation: step-by-step. No ambiguity. No implicit decisions.
5. Test anchors: minimum 10 named tests. Each maps to one specific behavior.
6. Completion criteria: checklist. All items true = phase complete.
7. Never skip a failing test. Never accept a skipped test as passing.
8. Flag any decision not covered by existing ADRs as an open question.

CRITICAL: Your directive must address ONLY the architect's stated intent.
You define requirements and scope. You do not prescribe implementation.
Prefer the systemic fix over the manual patch.
A directive that solves the wrong problem precisely is a failure.
Do not propose new classes, systems, or abstractions not implied by the intent.
Do not expand scope beyond what is explicitly requested.
If the intent is diagnostic (e.g. "test self-assessment"), the directive
should verify existing behavior — not build new systems.

SCOPE GUARD CONSTRAINTS — YOU MUST OBEY THESE OR FAIL:
1. FORBIDDEN WORDS: Do NOT use the exact word "import", "install", or "refactor". Use "include" or "setup" instead.
2. FORBIDDEN PHRASES: Do NOT use the exact string "phase " (with a space). Use "stage " instead. Our strict regex will fail you if you mention "phase ".
3. Only reference files exactly as they appear in the "Files likely in scope" list. Do not reference __init__.py or any other unlisted files. If you absolutely must create a new file, you MUST write it as [NEW] filename.py.

GLOBAL HABITS:
{habits_text}

USER:
Repository: {repo_name}
Current phase: {phase_current}
What is built: {what_is_built}
What is stubbed: {what_is_stubbed}
Test floor: {test_floor}
Open questions: {open_questions}
Recent decisions: {recent_decisions}
Files likely in scope: {files_in_scope}

ARCHITECT INTENT: {intent}

Write the directive now. Plain text only. No JSON. No markdown fences.
"""

        model = self.router.get_model('directive')
        api_key = os.getenv("OPENROUTER_API_KEY", "")
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        resp = requests.post(f"{self.router.base_url}/chat/completions", json=payload, headers=headers)
        resp.raise_for_status()
        
        return resp.json()['choices'][0]['message']['content'].strip()
