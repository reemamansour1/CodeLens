"""Small client for asking a locally running Ollama model to explain code."""

import json
from urllib.error import URLError
from urllib.request import Request, urlopen

DEFAULT_OLLAMA_MODEL = "qwen2.5-coder:3b"
OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"


def ask_ollama(prompt: str, model: str = DEFAULT_OLLAMA_MODEL) -> str:
    """Return one non-streaming chat response from Ollama running on this computer."""
    request_body = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
    ).encode("utf-8")
    request = Request(
        OLLAMA_CHAT_URL,
        data=request_body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=180) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except URLError as error:
        raise RuntimeError(
            "Could not reach Ollama. Open the Ollama app, then run 'ollama run "
            f"{model}' once to download the model."
        ) from error

    try:
        return str(payload["message"]["content"]).strip()
    except (KeyError, TypeError) as error:
        raise RuntimeError("Ollama returned an unexpected response.") from error

