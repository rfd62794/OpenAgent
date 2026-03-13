import requests
import json
from pathlib import Path

def fetch_and_parse_models():
    url = "https://openrouter.ai/api/v1/models"
    headers = {
        "HTTP-Referer": "https://github.com/OpenAgent/OpenAgent",
        "X-Title": "OpenAgent v0.2",
    }
    
    print(f"Fetching models from {url}...")
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"Error fetching models: {e}")
        return

    models = data.get("data", [])
    if not models:
        print("No models found in the API response.")
        return

    print(f"Found {len(models)} models. Generating markdown...")

    # Sort models by ID for easier navigation
    models.sort(key=lambda x: x.get("id", ""))

    lines = [
        "# OpenRouter Comprehensive Model List",
        f"\n*Auto-generated on {Path('.').absolute()}*",
        "\nThis document contains a full list of models available via OpenRouter, including pricing and context limits.",
        "\n| Model Name | Model ID | Input ($/1M) | Output ($/1M) | Context |",
        "| :--- | :--- | :--- | :--- | :--- |"
    ]

    for model in models:
        name = model.get("name", "Unknown")
        id = model.get("id", "Unknown")
        pricing = model.get("pricing", {})
        prompt = float(pricing.get("prompt", 0)) * 1000000
        completion = float(pricing.get("completion", 0)) * 1000000
        context = model.get("context_length", "Unknown")
        
        # Format pricing to 4 decimal places if small, else 2
        prompt_str = f"{prompt:.4f}" if prompt < 0.01 else f"{prompt:.2f}"
        comp_str = f"{completion:.4f}" if completion < 0.01 else f"{completion:.2f}"
        
        lines.append(f"| {name} | `{id}` | ${prompt_str} | ${comp_str} | {context} |")

    output_path = Path("docs/openrouter_models_full.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    
    print(f"Successfully saved {len(models)} models to {output_path}")

if __name__ == "__main__":
    fetch_and_parse_models()
