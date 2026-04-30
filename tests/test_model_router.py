from openagent.legacy.model_router import ModelRouter

def test_model_router_returns_stage1_model():
    router = ModelRouter()
    assert router.get_model('inventory') == 'deepseek/deepseek-chat-v3-0324'

def test_model_router_returns_stage2_model():
    router = ModelRouter()
    assert router.get_model('directive') == 'anthropic/claude-haiku-4-5'

def test_model_router_base_url_is_openrouter():
    router = ModelRouter()
    assert router.base_url == "https://openrouter.ai/api/v1"
