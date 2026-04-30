import pytest
from unittest.mock import patch, MagicMock
from openagent.legacy.assessor import StateAssessor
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

@patch('openagent.legacy.assessor.requests.post')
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

@patch('openagent.legacy.assessor.requests.post')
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

def test_assessor_ast_summary_capped():
    assessor = StateAssessor()
    large_ast = {f"file_{i}.py": {"classes": ["A", "B"]} for i in range(200)}
    scan_result = {"ast": large_ast}
    
    with patch('openagent.legacy.assessor.requests.post') as mock_post:
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            'choices': [{'message': {'content': "{\"repo_name\":\"r\",\"phase_current\":\"p\",\"what_is_built\":\"w\",\"what_is_stubbed\":[],\"test_floor\":{\"passing\":1,\"failing\":0,\"skipped\":0},\"open_questions\":[],\"recent_decisions\":[],\"files_in_scope\":[],\"complexity_flags\":[],\"doc_gaps\":[]}"}}]
        }
        mock_post.return_value = mock_resp
        assessor.router.get_model = MagicMock(return_value="dummy")
        
        assessor.assess(scan_result, {})
        
        payload = mock_post.call_args.kwargs['json']
        prompt = payload['messages'][0]['content']
        
        assert "... (truncated, 200 items total)" in prompt

def test_assessor_prompt_contains_truncation_notice():
    assessor = StateAssessor()
    scan_result = {"file_tree": ["file1.py", "... (truncated)"]}
    
    with patch('openagent.legacy.assessor.requests.post') as mock_post:
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            'choices': [{'message': {'content': "{\"repo_name\":\"r\",\"phase_current\":\"p\",\"what_is_built\":\"w\",\"what_is_stubbed\":[],\"test_floor\":{\"passing\":1,\"failing\":0,\"skipped\":0},\"open_questions\":[],\"recent_decisions\":[],\"files_in_scope\":[],\"complexity_flags\":[],\"doc_gaps\":[]}"}}]
        }
        mock_post.return_value = mock_resp
        assessor.router.get_model = MagicMock(return_value="dummy")
        
        assessor.assess(scan_result, {})
        
        payload = mock_post.call_args.kwargs['json']
        prompt = payload['messages'][0]['content']
        
        assert "... (truncated)" in prompt
