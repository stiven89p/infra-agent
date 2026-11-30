import math

import pytest

from app.tools import sla


# ------------------------------------------------------------ cálculos
def test_tres_nueves_anual():
    r = sla.downtime_permitido(99.9, "año")
    assert r["resultado"]["downtime_permitido"]["año"] == "8 h 45 min 36 s"
    assert r["resultado"]["nueves"] == 3.0


def test_tabla_todos_los_periodos():
    r = sla.downtime_permitido(99.99)
    assert set(r["resultado"]["downtime_permitido"]) == set(sla.PERIODOS_S)
    assert r["resultado"]["downtime_permitido"]["mes"] == "4 min 19 s"


def test_cien_por_ciento():
    r = sla.downtime_permitido(100, "mes")
    assert r["resultado"]["downtime_permitido"]["mes"] == "0 s"
    assert r["resultado"]["nueves"] is None
    assert r["notas"]


def test_cero_por_ciento():
    r = sla.downtime_permitido(0, "dia")
    assert r["resultado"]["downtime_permitido"]["dia"] == "1 d"


def test_disponibilidad_desde_downtime():
    r = sla.disponibilidad_desde_downtime(43.2, "mes")
    assert r["resultado"]["disponibilidad"] == "99.9 %"


def test_serie_y_paralelo():
    assert sla.serie([99, 99])["resultado"]["disponibilidad_total"] == "98.01 %"
    assert sla.paralelo([99, 99])["resultado"]["disponibilidad_total"] == "99.99 %"


def test_un_componente():
    assert sla.serie([99.5])["resultado"]["disponibilidad_total"] == "99.5 %"


def test_mtbf_mttr():
    r = sla.mtbf_mttr(999, 1)
    assert r["resultado"]["disponibilidad"] == "99.9 %"
    assert sla.mtbf_mttr(100, 0)["resultado"]["disponibilidad"] == "100 %"


def test_formato_duracion():
    assert sla.formato_duracion(0) == "0 s"
    assert sla.formato_duracion(0.25) == "250 ms"
    assert sla.formato_duracion(3661) == "1 h 1 min 1 s"


# ------------------------------------------------------------ validación
@pytest.mark.parametrize("v", [-1, 100.01, 150, "abc", None, math.nan, math.inf])
def test_porcentaje_invalido(v):
    with pytest.raises(sla.SLAError):
        sla.downtime_permitido(v)


def test_periodo_invalido():
    with pytest.raises(sla.SLAError):
        sla.downtime_permitido(99.9, "siglo")


def test_lista_vacia_y_larga():
    with pytest.raises(sla.SLAError):
        sla.serie([])
    with pytest.raises(sla.SLAError):
        sla.paralelo([99] * 51)


def test_downtime_mayor_que_periodo():
    with pytest.raises(sla.SLAError):
        sla.disponibilidad_desde_downtime(1441, "dia")
    with pytest.raises(sla.SLAError):
        sla.disponibilidad_desde_downtime(-5, "dia")


def test_mtbf_mttr_invalidos():
    with pytest.raises(sla.SLAError):
        sla.mtbf_mttr(0, 0)
    with pytest.raises(sla.SLAError):
        sla.mtbf_mttr(-10, 2)


# ------------------------------------------------------------ parser
@pytest.mark.parametrize("texto,op,kw", [
    ("¿Cuánto downtime al mes permite un SLA de 99,95 %?", "downtime_permitido",
     {"disp_pct": 99.95, "periodo": "mes"}),
    ("downtime anual para 99.9%", "downtime_permitido", {"disp_pct": 99.9, "periodo": "año"}),
    ("tres servidores de 99 % en paralelo", "paralelo", {"componentes": [99.0] * 3}),
    ("en serie: 99,9 %, 99,5 % y 99,99 %", "serie", {"componentes": [99.9, 99.5, 99.99]}),
    ("MTBF de 2000 horas y MTTR de 30 minutos", "mtbf_mttr", {"mtbf_h": 2000.0, "mttr_h": 0.5}),
    ("Si tuve 90 minutos de caída en el mes, ¿qué disponibilidad logré?",
     "disponibilidad_desde_downtime", {"downtime_min": 90.0, "periodo": "mes"}),
])
def test_parser(texto, op, kw):
    assert sla.parse_request(texto) == (op, kw)


@pytest.mark.parametrize("texto", [
    "calcula la disponibilidad",
    "MTBF de 500 h",
    "dos servidores en paralelo",
    "un servidor de 99 % en paralelo",
    "99 % en serie con 99,9 % en paralelo",
    "tengo 99 % y 98 %",
])
def test_parser_faltan_datos(texto):
    with pytest.raises(sla.FaltanDatos):
        sla.parse_request(texto)
