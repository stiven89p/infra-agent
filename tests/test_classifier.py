"""Pruebas de las reglas del clasificador (no usan el LLM: todas resuelven por regla)."""
import pytest

from app.classifier import clasificar


@pytest.mark.parametrize("q,tipo,regla", [
    ("Hola", "directa", "saludo"),
    ("/start", "directa", "comando"),
    ("¿Qué puedes hacer?", "directa", "ayuda"),
    ("MTBF 1000 h y MTTR 4 h", "calculo", "calculo_mtbf"),
    ("¿Cuánto downtime al mes permite 99,95 %?", "calculo", "calculo_porcentaje"),
    ("tres servidores de 99 % en paralelo", "calculo", "calculo_porcentaje"),
    ("¿Qué es un SLO?", "conceptual", "explicativa"),
    ("¿Qué bloques de direcciones privadas define la RFC 1918?", "conceptual", "dominio"),
    ("¿Qué es un hot site?", "conceptual", "explicativa"),
    ("¿Cómo funciona un pod en Kubernetes?", "conceptual", "dominio"),
    # casos que la v1 decidía mal (ver eval/results/traces_v1.md)
    ("¿Por qué Google no busca 100 % de disponibilidad?", "conceptual", "explicativa"),
    ("Si estuve caído 2 horas en el mes, ¿qué disponibilidad tuve?", "calculo", "calculo_duracion"),
    ("calcula la disponibilidad", "calculo", "calculo_sin_datos"),
    # una pregunta "qué es" con datos de cálculo explícitos sigue siendo cálculo
    ("¿Qué es 99,9 % en minutos de caída al mes?", "calculo", "calculo_porcentaje"),
])
def test_reglas(q, tipo, regla):
    d = clasificar(q)
    assert (d.tipo, d.regla) == (tipo, regla)
