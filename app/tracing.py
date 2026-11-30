"""Trazas de decisión: una línea JSON por consulta en logs/traces.jsonl."""
import json
import time
import uuid
from datetime import datetime, timezone

from app import config


class Trace:
    def __init__(self, question: str, user: str = "cli"):
        self.data = {
            "id": uuid.uuid4().hex[:8],
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "user": user,
            "question": question,
            "steps": [],
        }
        self._t0 = time.perf_counter()

    def step(self, name: str, **info):
        """Registra un paso (clasificación, recuperación, herramienta, generación...)."""
        info["t_ms"] = round((time.perf_counter() - self._t0) * 1000)
        self.data["steps"].append({"step": name, **info})

    def set(self, **kv):
        self.data.update(kv)

    def save(self) -> dict:
        self.data["latency_s"] = round(time.perf_counter() - self._t0, 2)
        config.TRACE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(config.TRACE_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(self.data, ensure_ascii=False) + "\n")
        return self.data
