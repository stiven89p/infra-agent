"""Clasificador de preguntas: reglas explícitas + respaldo LLM.

Tipos:
  calculo     -> se ejecuta la calculadora SLA
  conceptual  -> se consulta el corpus (RAG)
  directa     -> saludo, ayuda o fuera de dominio: respuesta corta sin RAG

Las reglas se evalúan EN ORDEN y gana la primera que coincide. Cada regla tiene un
nombre, que queda en la traza, para saber exactamente por qué se tomó una decisión.
Si ninguna regla coincide, se pregunta al modelo base (respuesta JSON).
"""
import json
import re
from dataclasses import dataclass

from app import config, llm

TIPOS = ("calculo", "conceptual", "directa")


@dataclass
class Decision:
    tipo: str
    regla: str     # nombre de la regla que decidió, o "llm" / "llm_error"
    motivo: str


def _rx(p):
    return re.compile(p, re.I)


NUMERO = _rx(r"\d")
PORCENTAJE = _rx(r"\d+(?:[.,]\d+)?\s*%")
DURACION = _rx(r"\d+(?:[.,]\d+)?\s*(segundos?|minutos?|min|horas?|h)\b")
SALUDO = _rx(r"^\s*(hola|buen[oa]s(\s+(d[ií]as|tardes|noches))?|hey|saludos|gracias|muchas gracias|"
             r"chao|adi[oó]s|qu[eé] tal|ok|vale)\b[\s!¡.,?¿a-záéíóúñ]{0,20}$")
AYUDA = _rx(r"qu[eé] (puedes|sabes) hacer|qui[eé]n eres|c[oó]mo (funcionas|te uso)|^ayuda\b|para qu[eé] sirves")
MTBF = _rx(r"\b(mtbf|mttr)\b")
PISTA_CALCULO = _rx(r"calcul|cu[aá]nto|cu[aá]ntos|cu[aá]nta|downtime|ca[ií]da|tiempo fuera|permite|"
                    r"nueves|\bserie\b|paralelo|redundan|r[eé]plicas|disponibilidad (total|logr|obten|resultante)")
DOMINIO = _rx(
    r"\b(sla|slo|sli|disponibilidad|availability|uptime|nube|cloud|iaas|paas|saas|contingencia|"
    r"recuperaci[oó]n|desastre|rto|rpo|backup|respaldo|copia de seguridad|redundancia|cidr|subred|"
    r"ipv4|direcci[oó]n(es)? ip|rfc|enrutamiento|presupuesto de error|error budget|fiabilidad|"
    r"confiabilidad|resiliencia|zona de disponibilidad|regi[oó]n|failover|conmutaci[oó]n|bia|"
    r"impacto al negocio|centro de datos|datacenter|servidor|infraestructura|latencia|elasticidad|"
    r"autoescalado|multi-?az|nist|aws|sre|monitoreo|incidente|alta disponibilidad|tolerancia a fallos|"
    r"datagrama|encabezado ip|ttl|fragmentaci[oó]n|direcciones privadas)\b")

# (nombre, función de prueba, tipo). Orden = prioridad.
REGLAS = [
    ("vacio", lambda t: not t.strip(), "directa"),
    ("comando", lambda t: t.strip().startswith("/"), "directa"),
    ("saludo", lambda t: bool(SALUDO.search(t)), "directa"),
    ("ayuda", lambda t: bool(AYUDA.search(t)), "directa"),
    ("calculo_mtbf", lambda t: bool(MTBF.search(t) and NUMERO.search(t)), "calculo"),
    ("calculo_porcentaje", lambda t: bool(PORCENTAJE.search(t)), "calculo"),
    ("calculo_duracion", lambda t: bool(DURACION.search(t) and PISTA_CALCULO.search(t)), "calculo"),
    ("dominio", lambda t: bool(DOMINIO.search(t)), "conceptual"),
]

PROMPT_LLM = (
    "Clasifica el mensaje de un usuario de un asistente de Infraestructura de TI.\n"
    "Tipos:\n"
    "- calculo: pide calcular disponibilidad, SLA, downtime, serie/paralelo o MTBF/MTTR con números.\n"
    "- conceptual: pregunta teórica sobre infraestructura de TI, nube, redes, continuidad, SRE.\n"
    "- directa: saludo, charla, o tema ajeno a la infraestructura de TI.\n"
    'Responde SOLO con JSON: {"tipo": "...", "motivo": "<máx. 15 palabras>"}'
)


def clasificar(pregunta: str) -> Decision:
    for nombre, prueba, tipo in REGLAS:
        if prueba(pregunta):
            return Decision(tipo, nombre, f"coincide la regla '{nombre}'")
    return _clasificar_llm(pregunta)


def _clasificar_llm(pregunta: str) -> Decision:
    try:
        raw = llm.chat(
            [{"role": "system", "content": PROMPT_LLM}, {"role": "user", "content": pregunta}],
            model=config.MODEL_BASE, temperature=0, json_mode=True, max_tokens=60,
        )
        data = json.loads(raw)
        tipo = str(data.get("tipo", "")).strip().lower()
        if tipo in TIPOS:
            return Decision(tipo, "llm", str(data.get("motivo", ""))[:120])
        return Decision("conceptual", "llm_error", f"tipo inválido del LLM: {raw[:60]!r}")
    except Exception as e:  # red caída, JSON inválido...
        # Opción segura: buscar en el corpus; si no hay nada relevante el umbral lo detecta.
        return Decision("conceptual", "llm_error", f"fallo del LLM: {type(e).__name__}")
