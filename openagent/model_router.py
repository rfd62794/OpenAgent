class ModelRouter:
    def __init__(self):
        self.base_url = "https://openrouter.ai/api/v1"

    def get_model(self, task_type: str) -> str:
        if task_type == 'inventory':
            return 'anthropic/claude-3.5-sonnet'
        elif task_type == 'directive':
            return 'anthropic/claude-haiku-4-5'
        return 'meta-llama/llama-3.3-70b-instruct:free'
