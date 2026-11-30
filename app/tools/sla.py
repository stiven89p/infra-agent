"""Calculadora de disponibilidad y SLA (herramienta propia del agente).

Operaciones:
  - downtime_permitido(disp_pct, periodo)      -> tiempo de caída permitido
  - disponibilidad_desde_downtime(min, periodo)-> % de disponibilidad
  - serie([a1, a2, ...])                       -> A = a1 * a2 * ...
  - paralelo([a1, a2, ...])                    -> A = 1 - (1-a1)(1-a2)...
  - mtbf_mttr(mtbf, mttr)                      -> A = MTBF / (MTBF + MTTR)

Todas las disponibilidades de entrada y salida se expresan en PORCENTAJE (0–100).
Convención de periodos: mes = 30 días, trimestre = 90 días, año = 365 días.
"""
from __future__ import annotations

import math
import re

PERIODOS_S = {
    "dia": 86_400,
    "semana": 7 * 86_400,
    "mes": 30 * 86_400,
    "trimestre": 90 * 86_400,
    "año": 365 * 86_400,
}
MAX_COMPONENTES = 50


class SLAError(ValueError):
    """Entrada inválida: el mensaje se muestra tal cual al usuario."""


class FaltanDatos(SLAError):
    """La pregunta es de cálculo pero faltan parámetros: el agente los pide."""


# ---------------------------------------------------------------- validación
def _num(x, nombre: str) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        raise SLAError(f"'{nombre}' debe ser un número (recibido: {x!r}).")
    if math.isnan(v) or math.isinf(v):
        raise SLAError(f"'{nombre}' no puede ser NaN ni infinito.")
    return v


def _pct(x, nombre: str = "disponibilidad") -> float:
    v = _num(x, nombre)
    if not 0 <= v <= 100:
        raise SLAError(f"La {nombre} debe estar entre 0 % y 100 % (recibido: {v} %).")
    return v


def _periodo(p: str) -> str:
    p = (p or "").lower().replace("día", "dia").replace("ano", "año")
    if p not in PERIODOS_S:
        raise SLAError(f"Periodo no válido: {p!r}. Use uno de: {', '.join(PERIODOS_S)}.")
    return p


def _lista(xs) -> list[float]:
    if not xs:
        raise SLAError("Se necesita al menos un componente.")
    if len(xs) > MAX_COMPONENTES:
        raise SLAError(f"Máximo {MAX_COMPONENTES} componentes.")
    return [_pct(x, f"disponibilidad del componente {i + 1}") for i, x in enumerate(xs)]


# ---------------------------------------------------------------- utilidades
def formato_duracion(seg: float) -> str:
    """12345.6 -> '3 h 25 min 46 s'. Redondea al segundo (o ms si < 1 s)."""
    if seg <= 0:
        return "0 s"
    if seg < 1:
        return f"{seg * 1000:.0f} ms"
    seg = round(seg)
    partes = []
    for nombre, tam in (("d", 86_400), ("h", 3_600), ("min", 60), ("s", 1)):
        if seg >= tam:
            q, seg = divmod(seg, tam)
            partes.append(f"{q} {nombre}")
    return " ".join(partes)


def _fmt_pct(v: float) -> str:
    return f"{v:.6f}".rstrip("0").rstrip(".") + " %"


def contar_nueves(disp_pct: float) -> float:
    """99.9 -> 3.0 ; 99.95 -> 3.3. 100 % -> infinito (se reporta como None)."""
    if disp_pct >= 100:
        return math.inf
    if disp_pct <= 0:
        return 0.0
    return round(-math.log10(1 - disp_pct / 100), 2)


# ---------------------------------------------------------------- operaciones
def downtime_permitido(disp_pct, periodo: str | None = None) -> dict:
    a = _pct(disp_pct)
    periodos = [_periodo(periodo)] if periodo else list(PERIODOS_S)
    tabla = {p: formato_duracion((1 - a / 100) * PERIODOS_S[p]) for p in periodos}
    notas = []
    if a == 100:
        notas.append("100 % implica cero caídas; en la práctica no es un objetivo alcanzable.")
    if a == 0:
        notas.append("0 % significa que el servicio está caído todo el periodo.")
    n = contar_nueves(a)
    return {
        "operacion": "downtime_permitido",
        "entradas": {"disponibilidad": _fmt_pct(a), "periodo": periodo or "todos"},
        "resultado": {"downtime_permitido": tabla,
                      "nueves": None if math.isinf(n) else n},
        "notas": notas,
    }


def disponibilidad_desde_downtime(downtime_min, periodo: str = "mes") -> dict:
    d = _num(downtime_min, "downtime")
    p = _periodo(periodo)
    if d < 0:
        raise SLAError("El downtime no puede ser negativo.")
    total_min = PERIODOS_S[p] / 60
    if d > total_min:
        raise SLAError(f"El downtime ({d} min) supera la duración del periodo ({total_min:.0f} min).")
    a = (1 - d / total_min) * 100
    return {
        "operacion": "disponibilidad_desde_downtime",
        "entradas": {"downtime": formato_duracion(d * 60), "periodo": p},
        "resultado": {"disponibilidad": _fmt_pct(round(a, 6))},
        "notas": [],
    }


def serie(componentes) -> dict:
    xs = _lista(componentes)
    a = math.prod(x / 100 for x in xs) * 100
    return {
        "operacion": "serie",
        "entradas": {"componentes": [_fmt_pct(x) for x in xs]},
        "resultado": {"disponibilidad_total": _fmt_pct(round(a, 6)),
                      "downtime_anual": formato_duracion((1 - a / 100) * PERIODOS_S["año"])},
        "notas": ["En serie la disponibilidad total es menor que la del componente más débil."]
        if len(xs) > 1 else [],
    }


def paralelo(componentes) -> dict:
    xs = _lista(componentes)
    a = (1 - math.prod(1 - x / 100 for x in xs)) * 100
    return {
        "operacion": "paralelo",
        "entradas": {"componentes": [_fmt_pct(x) for x in xs]},
        "resultado": {"disponibilidad_total": _fmt_pct(round(a, 6)),
                      "downtime_anual": formato_duracion((1 - a / 100) * PERIODOS_S["año"])},
        "notas": ["Supone fallos independientes y conmutación instantánea entre réplicas."],
    }


def mtbf_mttr(mtbf_h, mttr_h) -> dict:
    mtbf = _num(mtbf_h, "MTBF")
    mttr = _num(mttr_h, "MTTR")
    if mtbf < 0 or mttr < 0:
        raise SLAError("MTBF y MTTR no pueden ser negativos.")
    if mtbf + mttr == 0:
        raise SLAError("MTBF y MTTR no pueden ser ambos cero.")
    a = mtbf / (mtbf + mttr) * 100
    return {
        "operacion": "mtbf_mttr",
        "entradas": {"MTBF_h": mtbf, "MTTR_h": mttr},
        "resultado": {"disponibilidad": _fmt_pct(round(a, 6)),
                      "nueves": None if a >= 100 else contar_nueves(a)},
        "notas": ["MTTR = 0 implica disponibilidad del 100 %."] if mttr == 0 else [],
    }


# ---------------------------------------------------------------- parser de texto
_NUM = r"(\d+(?:[.,]\d+)?)"
_PCT = re.compile(_NUM + r"\s*%")
_DUR = re.compile(_NUM + r"\s*(segundos?|seg|s|minutos?|min|horas?|h)\b", re.I)
_MTBF = re.compile(r"mtbf\D{0,12}?" + _NUM + r"\s*(horas?|h|minutos?|min|d[ií]as?)?", re.I)
_MTTR = re.compile(r"mttr\D{0,12}?" + _NUM + r"\s*(horas?|h|minutos?|min|d[ií]as?)?", re.I)
_PALABRAS_NUM = {"dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6}
_CANT = re.compile(r"\b(\d+|dos|tres|cuatro|cinco|seis)\s+(?:servidores|nodos|r[eé]plicas|"
                   r"componentes|instancias|enlaces|equipos|discos|fuentes|copias)", re.I)
_PERIODO_PAL = [
    (r"\bd[ií]a(s|rio|ria)?\b", "dia"), (r"\bsemana(l|s)?\b", "semana"),
    (r"\bmes(es)?\b|\bmensual", "mes"), (r"\btrimestr", "trimestre"),
    (r"\baño|\banual|\bano\b", "año"),
]


def _f(s: str) -> float:
    return float(s.replace(",", "."))


def _horas(valor: str, unidad: str | None) -> float:
    v = _f(valor)
    u = (unidad or "h").lower()
    if u.startswith("min"):
        return v / 60
    if u.startswith("d"):
        return v * 24
    return v


def _detectar_periodo(t: str) -> str | None:
    for patron, p in _PERIODO_PAL:
        if re.search(patron, t):
            return p
    return None


def parse_request(texto: str) -> tuple[str, dict]:
    """Traduce la pregunta a (operación, argumentos). Lanza FaltanDatos si no alcanza.

    Orden de las reglas (de la más específica a la más general):
      1. MTBF y MTTR             -> mtbf_mttr
      2. "serie" / "paralelo"    -> serie o paralelo con los porcentajes encontrados
      3. duración sin porcentaje -> disponibilidad_desde_downtime
      4. un porcentaje           -> downtime_permitido
    """
    t = texto.lower()

    # 1. MTBF / MTTR
    if "mtbf" in t or "mttr" in t:
        m1, m2 = _MTBF.search(t), _MTTR.search(t)
        if not (m1 and m2):
            raise FaltanDatos("Para calcular con MTBF/MTTR necesito ambos valores, "
                              "por ejemplo: «MTBF 1000 h y MTTR 4 h».")
        return "mtbf_mttr", {"mtbf_h": _horas(*m1.groups()), "mttr_h": _horas(*m2.groups())}

    pcts = [_f(x) for x in _PCT.findall(t)]

    # 2. Serie / paralelo
    es_serie = "serie" in t or "cadena" in t
    es_par = "paralelo" in t or "redundan" in t or "réplica" in t or "replica" in t
    if es_serie or es_par:
        if es_serie and es_par:
            raise FaltanDatos("Mezclaste serie y paralelo: indícame una topología a la vez "
                              "(primero el bloque en paralelo y luego la serie).")
        if not pcts:
            raise FaltanDatos("Indícame la disponibilidad de cada componente en %, "
                              "por ejemplo: «dos servidores de 99,5 % en paralelo».")
        m = _CANT.search(t)
        if len(pcts) == 1 and m:
            n = m.group(1).lower()
            n = int(n) if n.isdigit() else _PALABRAS_NUM[n]
            pcts = pcts * n
        if len(pcts) == 1 and es_par:
            raise FaltanDatos("Solo encontré un componente. ¿Cuántas réplicas en paralelo hay?")
        return ("serie" if es_serie else "paralelo"), {"componentes": pcts}

    periodo = _detectar_periodo(t)

    # 3. Duración -> disponibilidad
    dur = _DUR.search(t)
    if dur and not pcts:
        v, u = _f(dur.group(1)), dur.group(2).lower()
        minutos = v / 60 if u.startswith("s") else v * 60 if u.startswith("h") else v
        return "disponibilidad_desde_downtime", {"downtime_min": minutos,
                                                  "periodo": periodo or "mes"}

    # 4. Porcentaje -> downtime permitido
    if len(pcts) == 1:
        return "downtime_permitido", {"disp_pct": pcts[0], "periodo": periodo}
    if len(pcts) > 1:
        raise FaltanDatos("Encontré varios porcentajes. ¿Los componentes están en serie o en paralelo?")

    raise FaltanDatos("No encontré datos numéricos. Ejemplos: «¿cuánto downtime permite 99,9 % al mes?», "
                      "«3 servidores de 99 % en paralelo», «MTBF 500 h y MTTR 2 h».")


OPERACIONES = {
    "downtime_permitido": downtime_permitido,
    "disponibilidad_desde_downtime": disponibilidad_desde_downtime,
    "serie": serie,
    "paralelo": paralelo,
    "mtbf_mttr": mtbf_mttr,
}


def ejecutar(texto: str) -> dict:
    """Punto de entrada del agente: texto -> resultado (dict). Propaga SLAError/FaltanDatos."""
    op, kwargs = parse_request(texto)
    return OPERACIONES[op](**kwargs)
