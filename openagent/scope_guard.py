from typing import Dict, Any, Tuple, List

class ScopeGuard:
    def check_floor(self, assessment: Dict[str, Any]) -> Tuple[bool, str]:
        floor = assessment.get("test_floor", {}) if "test_floor" in assessment else assessment
        if floor.get("failing", 0) > 0:
            return False, f"{floor.get('failing')} failing tests"
        if floor.get("skipped", 0) > 0:
            return False, f"{floor.get('skipped')} skipped tests"
        if floor.get("passing", 0) > 0:
            return True, "Floor OK"
        return False, "No passing tests found"

    def intent_matches(self, directive: str, intent: str) -> Tuple[bool, List[str]]:
        '''
        Checks whether the generated directive stays within the stated intent.
        Returns (ok: bool, flags: list[str]) where flags are overreach warnings.
        '''
        flags = []
        intent_lower = intent.lower()
        directive_lower = directive.lower()

        # Flag 1: new dependencies mentioned in directive not implied by intent
        dep_keywords = ['install', 'pip install', 'uv add', 'requirements', 'import']
        for kw in dep_keywords:
            if kw in directive_lower and kw not in intent_lower:
                flags.append(f'Possible new dependency introduced: keyword "{kw}" found in directive')

        # Flag 2: files mentioned that are outside expected scope
        if 'refactor' in directive_lower and 'refactor' not in intent_lower:
            flags.append('Directive contains refactor language not present in intent')

        # Flag 3: multiple phases mentioned when intent implies one
        phase_count = directive_lower.count('phase ')
        if phase_count > 2 and 'roadmap' not in intent_lower:
            flags.append(f'Directive mentions {phase_count} phases — possible scope expansion')

        ok = len(flags) == 0
        return ok, flags

