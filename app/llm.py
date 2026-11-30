"""Cliente HTTP mínimo para Ollama: chat y embeddings.

No usamos ninguna librería de agentes: son dos llamadas REST.
"""
import requests

from app import config

TIMEOUT = 300  # en CPU una respuesta puede tardar decenas de segundos


def chat(messages: list[dict], model: str | None = None, temperature: float = 0.2,
         json_mode: bool = False, max_tokens: int = 512) -> str:
    """Envía una lista de mensajes {role, content} y devuelve el texto generado."""
    payload = {
        "model": model or config.MODEL_FINAL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature, "num_predict": max_tokens, "num_ctx": 4096},
    }
    if json_mode:
        payload["format"] = "json"
    r = requests.post(f"{config.OLLAMA_URL}/api/chat", json=payload, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def embed(texts: list[str], model: str | None = None) -> list[list[float]]:
    """Devuelve un vector por cada texto (bge-m3 por defecto)."""
    r = requests.post(
        f"{config.OLLAMA_URL}/api/embed",
        json={"model": model or config.MODEL_EMBED, "input": texts},
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    return r.json()["embeddings"]
