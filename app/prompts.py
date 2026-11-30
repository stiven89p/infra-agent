"""Prompt de sistema ÚNICO y construcción del mensaje de usuario.

El mismo SYSTEM_PROMPT y el mismo formato de mensaje se usan:
  - en producción,
  - en el dataset de entrenamiento (data/train.jsonl),
  - en las dos versiones de la comparación.
Así, en la comparación solo varía el elemento evaluado (los pesos o los ejemplos).
"""
import json

SYSTEM_PROMPT = (
    "Eres InfraBot, un asistente de Infraestructura de TI. Reglas:\n"
    "1. Responde siempre en español, de forma breve y técnica.\n"
    "2. Si el mensaje trae FRAGMENTOS, usa SOLO la información de esos fragmentos. "
    "Si no contienen la respuesta, dilo explícitamente.\n"
    "3. Cuando uses fragmentos, cita cada afirmación con [n] y termina con una línea "
    "'Fuentes:' que liste las citas usadas.\n"
    "4. Si el mensaje trae RESULTADO DE LA HERRAMIENTA, no recalcules: explica los valores tal como vienen.\n"
    "5. Formato: una línea en negrita con la respuesta directa, luego de 2 a 4 viñetas."
)

INSTRUCCION_DIRECTA = "(Mensaje directo: no requiere corpus ni herramienta.)"


def formatear_fragmentos(fragmentos, max_chars: int | None = None) -> str:
    bloques = []
    for i, f in enumerate(fragmentos, start=1):
        texto = f["texto"] if isinstance(f, dict) else f.texto
        cita = f["cita"] if isinstance(f, dict) else f.cita
        if max_chars and len(texto) > max_chars:
            texto = texto[:max_chars].rsplit(" ", 1)[0] + " …"
        bloques.append(f"[{i}] ({cita})\n{texto}")
    return "\n\n".join(bloques)


def mensaje_usuario(tipo: str, pregunta: str, fragmentos=None, resultado=None,
                    max_chars: int | None = None) -> str:
    """Construye el contenido del turno 'user' según el tipo de pregunta."""
    if tipo == "conceptual":
        return f"PREGUNTA: {pregunta}\n\nFRAGMENTOS:\n{formatear_fragmentos(fragmentos, max_chars)}"
    if tipo == "calculo":
        return (f"PREGUNTA: {pregunta}\n\nRESULTADO DE LA HERRAMIENTA (calculadora SLA):\n"
                f"{json.dumps(resultado, ensure_ascii=False, indent=1)}")
    return f"PREGUNTA: {pregunta}\n\n{INSTRUCCION_DIRECTA}"
