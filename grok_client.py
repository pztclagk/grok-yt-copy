"""Minimal xAI Grok API client (standard library only)."""
import json
import os
import urllib.error
import urllib.request

API_BASE = os.getenv("XAI_API_BASE", "https://api.x.ai/v1")
DEFAULT_MODEL = os.getenv("XAI_MODEL", "grok-4.7")


class GrokError(RuntimeError):
    pass


def load_dotenv(path: str = ".env") -> None:
    """Load KEY=VALUE lines from .env into os.environ (no overwrite)."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def chat_json(system: str, user: str, model: str | None = None,
              temperature: float = 0.9, timeout: int = 120) -> dict:
    """Send a chat request and parse the JSON object the model returns."""
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        raise GrokError("XAI_API_KEY is not set. Copy .env.example to .env and add your key.")

    body = {
        "model": model or DEFAULT_MODEL,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    req = urllib.request.Request(
        f"{API_BASE}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:500]
        raise GrokError(f"xAI API error {e.code}: {detail}") from e
    except urllib.error.URLError as e:
        raise GrokError(f"Network error: {e.reason}") from e

    try:
        content = payload["choices"][0]["message"]["content"]
        return json.loads(content)
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        raise GrokError(f"Unexpected response format: {str(payload)[:500]}") from e
