"""Few-shot dinámico (respaldo de la Ruta 2).

Banco de ejemplos: data/train.jsonl (el mismo dataset del fine-tuning), con un campo
"tipo". La selección es POR CLASIFICACIÓN: se toman ejemplos del mismo tipo que la
pregunta actual, junto con una instrucción especializada para ese tipo.
Dentro del tipo se rota el punto de inicio con un hash estable de la pregunta, así
que preguntas distintas reciben ejemplos distintos y el resultado es reproducible.
"""
import hashlib
import json
from functools import lru_cache

from app import config, prompts

INSTRUCCIONES_TIPO = {
    "conceptual": "Tipo CONCEPTUAL: responde solo con los fragmentos, cita con [n] y cierra con 'Fuentes:'.",
    "calculo": "Tipo CÁLCULO: reporta los valores exactos de la herramienta; explica la fórmula "
               "y cierra con 'Herramienta: calculadora SLA (<operación>)'.",
    "directa": "Tipo DIRECTA: responde en una o dos frases, sin viñetas ni fuentes.",
}
MAX_CHARS_EJEMPLO = 300   # recorta los fragmentos de los ejemplos para ahorrar tokens


@lru_cache(maxsize=1)
def cargar_banco() -> dict[str, list[dict]]:
    banco: dict[str, list[dict]] = {}
    with open(config.FEWSHOT_BANK, encoding="utf-8") as f:
        for linea in f:
            if linea.strip():
                ej = json.loads(linea)
                banco.setdefault(ej["tipo"], []).append(ej)
    return banco


def seleccionar(tipo: str, pregunta: str, n: int | None = None) -> list[dict]:
    n = n or config.FEWSHOT_N
    candidatos = cargar_banco().get(tipo, [])
    if not candidatos:
        return []
    inicio = int(hashlib.md5(pregunta.encode()).hexdigest(), 16) % len(candidatos)
    return [candidatos[(inicio + i) % len(candidatos)] for i in range(min(n, len(candidatos)))]


def mensajes(tipo: str, pregunta: str, n: int | None = None) -> tuple[list[dict], list[str]]:
    """Devuelve (mensajes a insertar tras el system prompt, ids de los ejemplos usados)."""
    ejemplos = seleccionar(tipo, pregunta, n)
    if not ejemplos:
        return [], []
    msgs = [{"role": "system", "content": "INSTRUCCIÓN ESPECIALIZADA. " + INSTRUCCIONES_TIPO[tipo]
             + " A continuación hay ejemplos resueltos."}]
    for ej in ejemplos:
        msgs.append({"role": "user", "content": prompts.mensaje_usuario(
            ej["tipo"], ej["pregunta"], ej.get("fragmentos"), ej.get("resultado"), MAX_CHARS_EJEMPLO)})
        msgs.append({"role": "assistant", "content": ej["respuesta"]})
    return msgs, [ej["id"] for ej in ejemplos]
