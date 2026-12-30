"""Optional LLM call for role identification. Talks to any
OpenAI-compatible chat completions endpoint (default: a local Ollama
server). If it's unreachable or unset, callers fall back to the
keyword heuristic -- nothing in this project requires a paid API key.
"""
import requests

from config import FORGE_ENDPOINT, FORGE_MODEL, FORGE_API_KEY


def ask_llm(prompt: str, timeout: float = 5.0):
    """Returns the model's reply text, or None if the endpoint is unreachable."""
    try:
        resp = requests.post(
            f"{FORGE_ENDPOINT.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {FORGE_API_KEY}"},
            json={
                "model": FORGE_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0,
            },
            timeout=timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    except Exception:
        return None
