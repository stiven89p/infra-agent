# Revisión manual de los pares con coseno entre 0,80 y 0,90

Resultado automático (`eval/check_leakage.py`, ver `leakage_report.md`): **0 fugas** en 3 150 pares (105 de entrenamiento × 30 de evaluación).

Los 7 pares que quedaron para revisión manual son **todos de cálculo**. Comparten la plantilla («MTBF… MTTR…», «¿cuánto tiempo de caída… SLO…», «réplicas en paralelo…»), pero **cambian los datos y, por tanto, el problema**:

| Par | Pregunta de evaluación | Pregunta de entrenamiento | Veredicto |
|---|---|---|---|
| c08 ↔ t33 | MTBF 720 h, MTTR 3 h | MTBF 2000 h, MTTR 4 h | No es fuga: otros datos y otro resultado |
| c08 ↔ t36 | MTBF 720 h, MTTR 3 h | MTBF 90 días, MTTR 2 h | No es fuga: otros datos y otras unidades |
| c06 ↔ t02 | 99,9 % por trimestre | 99,99 % al año | No es fuga: otro objetivo y otro periodo |
| c07 ↔ t28 | 4 × 98 % en paralelo | 99,5 % y 99 % en paralelo | No es fuga: otro número de réplicas y otros valores |
| c06 ↔ t12 | 99,9 % por trimestre | 99 % por semana | No es fuga: otro objetivo y otro periodo |
| c08 ↔ t38 | MTBF 720 h, MTTR 3 h | MTBF 300 h, MTTR 12 h | No es fuga: otros datos |
| c09 ↔ t23 | firewall/servidor/BD en serie (3 componentes) | DNS 100 % + servidor 99 % en serie | No es fuga: otros componentes y valores |

Justificación: la comparación mide si el modelo **reporta correctamente el resultado de la herramienta** y respeta el formato. Con otros números, la respuesta correcta es otra, así que el modelo no puede acertar por memorización. Todas las preguntas **conceptuales** de entrenamiento tienen coseno < 0,80 con cualquier pregunta de evaluación.
