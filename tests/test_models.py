from openagent.legacy.models import AssessmentResult, TestFloor

def test_models_assessment_result_has_required_keys():
    req = ['repo_name','phase_current','what_is_built','what_is_stubbed','test_floor','open_questions','recent_decisions','files_in_scope','complexity_flags','doc_gaps']
    assert set(AssessmentResult.__annotations__.keys()) == set(req)

def test_models_test_floor_ok_false_when_failing():
    tf = TestFloor(passing=10, failing=1, skipped=0, ok=False)
    assert tf['ok'] is False

def test_models_test_floor_ok_false_when_skipped():
    tf = TestFloor(passing=10, failing=0, skipped=1, ok=False)
    assert tf['ok'] is False
