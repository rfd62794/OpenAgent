import pytest
from unittest.mock import patch, MagicMock
from openagent.assessor import StateAssessor
import json

def test_assessor_parse_strips_markdown_fences():
    assessor = StateAssessor()
    raw = "```json\n{\"repo_name\":\"r\",\"phase_current\":\"p\",\"what_is_built\":\"w\",\"what_is_stubbed\":[],\"test_floor\":{\"passing\":1,\"failing\":0,\"skipped\":0},\"open_questions\":[],\"recent_decisions\":[],\"files_in_scope\":[],\"complexity_flags\":[],\"doc_gaps\":[]}\n```"
    res = assessor.parse_assessment_response(raw)
    assert res["repo_name"] == "r"

def test_assessor_parse_raises_on_missing_keys():
    assessor = StateAssessor()
    raw = "{\"repo_name\":\"r\"}"
    with pytest.raises(ValueError, match="missing keys"):
        assessor.parse_assessment_response(raw)

def test_assessor_parse_computes_floor_ok():
    assessor = StateAssessor()
    raw = "{\"repo_name\":\"r\",\"phase_current\":\"p\",\"what_is_built\":\"w\",\"what_is_stubbed\":[],\"test_floor\":{\"passing\":1,\"failing\":0,\"skipped\":0},\"open_questions\":[],\"recent_decisions\":[],\"files_in_scope\":[],\"complexity_flags\":[],\"doc_gaps\":[]}"
    res = assessor.parse_assessment_response(raw)
    assert res["test_floor"]["ok"] is True

@patch('openagent.assessor.requests.post')
def test_assessor_assess_calls_model_router(mock_post):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        'choices': [{'message': {'content': "{\"repo_name\":\"r\",\"phase_current\":\"p\",\"what_is_built\":\"w\",\"what_is_stubbed\":[],\"test_floor\":{\"passing\":1,\"failing\":0,\"skipped\":0},\"open_questions\":[],\"recent_decisions\":[],\"files_in_scope\":[],\"complexity_flags\":[],\"doc_gaps\":[]}"}}]
    }
    mock_post.return_value = mock_resp
    
    assessor = StateAssessor()
    assessor.router.get_model = MagicMock(return_value="deepseek/deepseek-chat-v3-0324")
    assessor.assess({}, {})
    
    assessor.router.get_model.assert_called_with('inventory')
    mock_post.assert_called_once()

@patch('openagent.assessor.requests.post')
def test_assessor_verbose_false_suppresses_output(mock_post, capfd):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        'choices': [{'message': {'content': "{\"repo_name\":\"r\",\"phase_current\":\"p\",\"what_is_built\":\"w\",\"what_is_stubbed\":[],\"test_floor\":{\"passing\":1,\"failing\":0,\"skipped\":0},\"open_questions\":[],\"recent_decisions\":[],\"files_in_scope\":[],\"complexity_flags\":[],\"doc_gaps\":[]}"}}]
    }
    mock_post.return_value = mock_resp
    
    assessor = StateAssessor(verbose=False)
    assessor.assess({}, {})
    captured = capfd.readouterr()
    assert "Assessment Result" not in captured.out
