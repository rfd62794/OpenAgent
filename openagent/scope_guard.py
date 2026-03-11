from typing import Dict, Any

class ScopeGuard:
    def check_floor(self, assessment: Dict[str, Any]) -> bool:
        floor = assessment.get("test_floor", {})
        if floor.get("failing", 0) > 0:
            return False
        if floor.get("skipped", 0) > 0:
            return False
        if floor.get("passing", 0) > 0:
            return True
        return False
