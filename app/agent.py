"""Ciclo de decisión del agente (escrito a mano, sin agentes prefabricados).

    pregunta
       │
       ▼
  1. clasificar()  ──► calculo | conceptual | directa        (traza: regla y motivo)
       │
       ├─ calculo    ► 2a. sla.ejecutar()  ─► error/faltan datos: se responde sin LLM
       ├─ conceptual ► 2b. rag.retrieve(k) ─► score < umbral: "no está en el corpus"
       └─ directa    ► 2c. sin contexto (si la eligió el LLM: fuera de dominio, sin generar)
       │
       ▼
  3. redactar() con el modelo final (ajustado), opcionalmente con few-shot
  4. postproceso: verificar citas y añadir 'Fuentes:' si el modelo la omitió
  5. guardar traza
"""
import re
from dataclasses import dataclass, field

from app import classifier, config, fewshot, llm, prompts, rag
from app.tools import sla
from app.tracing import Trace

NO_ENCONTRADO = ("No encontré información sobre eso en el corpus de documentos del curso, "
                 "así que prefiero no responder de memoria. Intenta reformular la pregunta "
                 "o pregunta sobre disponibilidad, SLA/SLO, nube (NIST), continuidad, "
                 "fiabilidad en AWS o direccionamiento IPv4.")
FUERA_DE_DOMINIO = ("Eso está fuera de mi especialidad: soy un asistente de Infraestructura de TI. "
                    "Puedo explicar conceptos (SLA/SLO, nube, continuidad, fiabilidad, IPv4) citando "
                    "documentos, o calcular disponibilidad y downtime. Escribe /start para ver ejemplos.")


@dataclass
class Respuesta:
    texto: str
    tipo: str
    traza: dict = field(default_factory=dict)


def redactar(tipo: str, pregunta: str, fragmentos=None, resultado=None,
             model: str | None = None, fewshot_mode: str | None = None) -> tuple[str, list[str]]:
    """Paso de generación, aislado para que la comparación lo llame con el mismo contexto."""
    mode = fewshot_mode if fewshot_mode is not None else config.FEWSHOT_MODE
    msgs = [{"role": "system", "content": prompts.SYSTEM_PROMPT}]
    ejemplos_ids: list[str] = []
    if mode == "tipo":
        extra, ejemplos_ids = fewshot.mensajes(tipo, pregunta)
        msgs.extend(extra)
    msgs.append({"role": "user", "content": prompts.mensaje_usuario(tipo, pregunta, fragmentos, resultado)})
    return llm.chat(msgs, model=model or config.MODEL_FINAL), ejemplos_ids


def _verificar_citas(texto: str, fragmentos) -> dict:
    usadas = sorted({int(n) for n in re.findall(r"\[(\d+)\]", texto)})
    validas = [n for n in usadas if 1 <= n <= len(fragmentos)]
    return {"citas_usadas": usadas, "citas_invalidas": [n for n in usadas if n not in validas],
            "tiene_linea_fuentes": "fuentes:" in texto.lower()}


def responder(pregunta: str, user: str = "cli", model: str | None = None,
              fewshot_mode: str | None = None) -> Respuesta:
    tr = Trace(pregunta, user)

    # 1. Clasificar
    d = classifier.clasificar(pregunta)
    tr.step("clasificar", tipo=d.tipo, regla=d.regla, motivo=d.motivo)
    tr.set(tipo=d.tipo)

    fragmentos, resultado = None, None

    # 2a. Herramienta
    if d.tipo == "calculo":
        try:
            resultado = sla.ejecutar(pregunta)
            tr.step("herramienta", nombre="calculadora_sla", operacion=resultado["operacion"],
                    entradas=resultado["entradas"], resultado=resultado["resultado"])
        except sla.SLAError as e:  # incluye FaltanDatos
            tr.step("herramienta", nombre="calculadora_sla", error=str(e), clase=type(e).__name__)
            tr.set(ruta="herramienta_error")
            return Respuesta(f"⚠️ {e}", d.tipo, tr.save())
        tr.set(ruta="herramienta")

    # 2b. RAG
    elif d.tipo == "conceptual":
        fragmentos = rag.retrieve(pregunta)
        mejor = fragmentos[0].score if fragmentos else 0.0
        tr.step("recuperar", k=len(fragmentos), mejor_score=mejor, umbral=config.RAG_MIN_SCORE,
                fragmentos=[{"cita": f.cita, "score": f.score} for f in fragmentos])
        if mejor < config.RAG_MIN_SCORE:
            tr.set(ruta="rag_sin_resultados")
            return Respuesta(NO_ENCONTRADO, d.tipo, tr.save())
        tr.set(ruta="rag")

    # 2c. Directa
    else:
        # v2: saludo y ayuda llegan por regla; si fue el LLM quien eligió "directa", el tema está
        # fuera de dominio y se responde sin generar (traza v1/v2 #13: el modelo inventó un dato)
        if d.regla == "llm":
            tr.set(ruta="fuera_de_dominio")
            return Respuesta(FUERA_DE_DOMINIO, d.tipo, tr.save())
        tr.set(ruta="directa")

    # 3. Redactar
    modelo = model or config.MODEL_FINAL
    texto, ejemplos = redactar(d.tipo, pregunta, fragmentos, resultado, modelo, fewshot_mode)
    tr.step("redactar", modelo=modelo, fewshot=ejemplos or None, chars=len(texto))

    # 4. Postproceso de citas (solo producción; la comparación usa la salida cruda)
    if fragmentos:
        chk = _verificar_citas(texto, fragmentos)
        if not chk["tiene_linea_fuentes"]:
            usadas = [n for n in chk["citas_usadas"] if n not in chk["citas_invalidas"]] or [1]
            texto += "\n\nFuentes: " + "; ".join(f"[{n}] {fragmentos[n - 1].cita}" for n in usadas)
            chk["fuentes_añadidas"] = True
        tr.step("verificar_citas", **chk)

    return Respuesta(texto, d.tipo, tr.save())


if __name__ == "__main__":  # modo consola:  python -m app.agent
    import json
    import sys
    while True:
        try:
            q = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            sys.exit(0)
        r = responder(q)
        print(r.texto)
        print(json.dumps(r.traza, ensure_ascii=False, indent=1))
