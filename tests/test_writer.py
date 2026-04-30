import pytest
from unittest.mock import patch, MagicMock
from openagent.legacy.writer import DirectiveWriter

def test_writer_intent_fallback_uses_what_is_next():
    writer = DirectiveWriter()
    writer.router.get_model = MagicMock(return_value="model")
    
    with patch('openagent.legacy.writer.requests.post') as mock_post:
        mock_resp = MagicMock()
        mock_resp.json.return_value = {'choices': [{'message': {'content': 'Directive output'}}]}
        mock_post.return_value = mock_resp
        
        assessment = {"what_is_next": "Build X"}
        writer.write(assessment, None, {})
        
        mock_post.assert_called_once()
        args = mock_post.call_args[1]['json']['messages'][0]['content']
        assert "ARCHITECT INTENT: Build X" in args

def test_writer_intent_fallback_raises_when_both_missing():
    writer = DirectiveWriter()
    with pytest.raises(ValueError, match="No intent provided"):
        writer.write({"what_is_next": ""}, None, {})

@patch('openagent.legacy.writer.requests.post')
def test_writer_write_calls_model_router(mock_post):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {'choices': [{'message': {'content': 'Directive output'}}]}
    mock_post.return_value = mock_resp
    
    writer = DirectiveWriter()
    writer.router.get_model = MagicMock(return_value="anthropic/claude-haiku-4-5")
    
    writer.write({"what_is_next": "Next"}, "Intent", {})
    writer.router.get_model.assert_called_with('directive')
    mock_post.assert_called_once()
