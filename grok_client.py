"""Minimal xAI Grok API client (standard library only)."""
import json
import os
import urllib.error
import urllib.request

# 프로바이더별 환경변수 이름과 기본값 (기본은 grok)
PROVIDERS = {
    "grok": {
        "key": "XAI_API_KEY",
        "model": ("XAI_MODEL", "grok-4.7"),
        "base": ("XAI_API_BASE", "https://api.x.ai/v1"),
        "label": "Grok",
    },
    "gemini": {
        "key": "GEMINI_API_KEY",
        "model": ("GEMINI_MODEL", "gemini-flash-latest"),
        "base": ("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta/openai"),
        "label": "Gemini",
    },
}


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


def get_provider() -> dict:
    """LLM_PROVIDER(grok|gemini, 기본 grok)에 맞는 설정을 돌려준다. 호출 시점에 환경변수를 읽는다."""
    name = (os.getenv("LLM_PROVIDER") or "grok").strip().lower()
    if name not in PROVIDERS:
        raise GrokError(f"LLM_PROVIDER must be 'grok' or 'gemini' (got '{name}').")
    cfg = PROVIDERS[name]
    return {
        "name": name,
        "label": cfg["label"],
        "key_var": cfg["key"],
        "api_key": os.getenv(cfg["key"]) or "",
        "model": os.getenv(cfg["model"][0]) or cfg["model"][1],
        "base": (os.getenv(cfg["base"][0]) or cfg["base"][1]).rstrip("/"),
    }


def chat_json(system: str, user: str, model: str | None = None,
              temperature: float = 0.9, timeout: int = 120) -> dict:
    """Send a chat request and parse the JSON object the model returns."""
    prov = get_provider()
    api_key = prov["api_key"]
    if not api_key:
        raise GrokError(f"{prov['key_var']} is not set (provider: {prov['name']}). "
                        "Copy .env.example to .env and add your key.")

    body = {
        "model": model or prov["model"],
        "temperature": temperature,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    req = urllib.request.Request(
        f"{prov['base']}/chat/completions",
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
        raise GrokError(f"{prov['label']} API error {e.code}: {detail}") from e
    except urllib.error.URLError as e:
        raise GrokError(f"Network error: {e.reason}") from e

    try:
        content = payload["choices"][0]["message"]["content"]
        return json.loads(content)
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        raise GrokError(f"Unexpected response format: {str(payload)[:500]}") from e
