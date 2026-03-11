from typing import Dict, Any, Tuple, List

import re

class ScopeGuard:
    def check_floor(self, assessment: Dict[str, Any], override: bool = False, override_reason: str = "") -> Tuple[bool, str]:
        floor = assessment.get("test_floor", {}) if "test_floor" in assessment else assessment
        failing = floor.get("failing", 0)
        skipped = floor.get("skipped", 0)
        
        if override:
            warning_message = f"⚠ OVERRIDE ACTIVE — TEST FLOOR NOT ENFORCED\nReason: {override_reason}\nCurrent floor: {failing} failing, {skipped} skipped\nThis directive was generated with a broken test floor.\nRestore the floor before this directive is considered complete."
            return True, warning_message
            
        if failing > 0:
            return False, f"{failing} failing tests"
        if skipped > 0:
            return False, f"{skipped} skipped tests"
        if floor.get("passing", 0) > 0:
            return True, "Floor OK"
        return False, "No passing tests found"

    def intent_matches(self, directive: str, intent: str, files_in_scope: List[str]) -> Tuple[bool, List[str]]:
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

        # Flag 4: file-scope validation
        if not files_in_scope:
            flags.append('NOTE: files_in_scope is empty. File-scope validation skipped.')
        else:
            mentioned = re.findall(r'\b[\w/]+\.py\b', directive_lower)
            for fname in mentioned:
                basename = fname.split('/')[-1]
                in_scope = any(basename in f for f in files_in_scope)
                marked_new = '[new]' in directive_lower and basename in directive_lower
                if not in_scope and not marked_new:
                    flags.append(f'File referenced but not in scope and not marked [NEW]: {fname}')

        ok = len([f for f in flags if not f.startswith('NOTE:')]) == 0
        return ok, flags

    def build_overreach_report(self, flags: List[str]) -> str:
        report = "=== Scope Overreach Detected ===\n"
        for i, flag in enumerate(flags, 1):
            report += f"{i}. {flag}\n"
        return report
