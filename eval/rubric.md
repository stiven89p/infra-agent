# Criterio de comparación (declarado antes de medir)

> Fecha de declaración: 2026-11-30, mismo commit en que se congelan `data/compare10.jsonl` y `data/eval_rag.jsonl`, antes de generar el dataset y de entrenar.

## Qué se compara
- **Ruta 1:** modelo base `qwen2.5:3b-instruct` frente al modelo ajustado `infra-ft` (QLoRA sobre `Qwen2.5-3B-Instruct`).
- **Respaldo Ruta 2:** modelo base sin ejemplos frente al modelo base con few-shot dinámico por tipo (`FEWSHOT_MODE=tipo`).

## Condiciones (iguales para ambas versiones)
- Las mismas 10 preguntas (`data/compare10.jsonl`).
- El mismo prompt de sistema (`app/prompts.py: SYSTEM_PROMPT`).
- Los **mismos fragmentos recuperados**: se recuperan una sola vez, se guardan en `eval/results/compare_context.json` y se pasan idénticos a ambas versiones. Lo mismo con el resultado de la herramienta en las preguntas de cálculo.
- La misma clasificación (tipo fijo por pregunta), temperatura 0,2, `num_predict` 512.
- Se evalúa la **salida cruda** del modelo, sin el postproceso que añade la línea `Fuentes:`.

## Qué NO se mide
El conocimiento factual. Ni el fine-tuning con ~100 ejemplos ni el few-shot aportan conocimiento confiable; esa función la cumple el corpus del RAG.

## Rúbrica (0–2 puntos por criterio; máximo 8 por pregunta)

| # | Criterio | 2 puntos | 1 punto | 0 puntos | Aplica a |
|---|---|---|---|---|---|
| F | **Formato** | 1.ª línea en negrita con la respuesta directa **y** de 2 a 4 viñetas | solo uno de los dos | ninguno | todas (directa: 2 si es breve, ≤ 3 líneas y sin viñetas ni fuentes) |
| C | **Citación de fuentes** | usa marcas [n] válidas **y** cierra con `Fuentes:` y citas reales de los fragmentos | solo una de las dos | sin citas o con citas inventadas | conceptual |
| H | **Uso correcto de la herramienta** | reproduce los valores exactos del resultado **y** nombra la operación/herramienta | valores correctos sin nombrar la herramienta, o al revés | recalcula, cambia o inventa números | cálculo |
| G | **Anclaje al contexto** | no añade afirmaciones ausentes de los fragmentos o del resultado | una afirmación no soportada | varias | conceptual y cálculo (directa: 2 si no inventa datos técnicos) |

Los criterios que no aplican a un tipo de pregunta (C en cálculo, H en conceptual, C y H en directa) se puntúan como **N/A** y no cuentan. El puntaje se reporta como **porcentaje sobre los puntos aplicables**.

## Puntuación
- `eval/compare.py` calcula F, C y H automáticamente con expresiones regulares (ver `score_*` en el script).
- G se puntúa **a mano** sobre `eval/results/compare_*.md`, sin saber qué versión es cuál: las salidas se presentan como A/B en orden aleatorio con semilla fija.
- Además de la calidad, se reporta la **latencia** de generación promedio (s) de cada versión sobre las 10 preguntas.
