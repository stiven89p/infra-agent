# Trazas de decisión del agente

Cada consulta deja una línea JSON en `logs/traces.jsonl` (`app/tracing.py`) con:
- `steps[0]` **clasificar**: `tipo`, la `regla` que decidió (o `llm`) y su `motivo`.
- **herramienta**: operación, entradas y resultado, o el error/faltan datos.
- **recuperar**: k, mejor score, umbral y la cita y el score de cada fragmento.
- **redactar**: modelo, ids de los ejemplos few-shot usados y longitud.
- **verificar_citas**: citas usadas, citas inválidas y si se añadió la línea `Fuentes:`.
- `ruta` final y `latency_s`.

## Conjuntos

| Archivo | Contenido |
|---|---|
| [traces_v1.md](traces_v1.md) / [traces_v1.jsonl](traces_v1.jsonl) | 13 conversaciones con el **clasificador v1** (commit `a160e60`) |
| [traces_v2_correccion.md](traces_v2_correccion.md) | Las 6 conversaciones afectadas, repetidas con el **clasificador v2** |
| [traces_v2_fuera_dominio.md](traces_v2_fuera_dominio.md) | La #13 tras la segunda corrección (fuera de dominio sin generar) |

Las trazas de desarrollo usan como redactor el modelo **base** (`qwen2.5:3b-instruct`), porque el ajustado se entrena en Colab. Las trazas de producción con `infra-ft` quedan en el `logs/traces.jsonl` del VPS.

## Decisiones incorrectas y su corrección

| # | Pregunta | v1: decisión (regla) | Resultado v1 | Corrección v2 | v2: decisión (regla) |
|---|---|---|---|---|---|
| 6 | ¿Por qué Google no busca 100 % de disponibilidad? | **calculo** (`calculo_porcentaje`) | La herramienta calculó el downtime de 100 % (0 s): no responde la pregunta | Nueva regla `explicativa` **antes** de las de cálculo: «por qué / qué es / qué significa…» sin términos de cálculo explícitos → conceptual | conceptual (`explicativa`) → RAG (SRE Book) |
| 7 | Si estuve caído 2 horas en el mes, ¿qué disponibilidad tuve? | **conceptual** (`dominio`) | El modelo **inventó** 99,97 % a partir de un fragmento de AWS sobre MTBF | `PISTA_CALCULO` reconoce «caído/caídos» y «estuve/tuvimos» | calculo (`calculo_duracion`) → 99,722222 % |
| 10 | calcula la disponibilidad | **conceptual** (`dominio`) | Respuesta genérica, con fórmulas mal explicadas | Nueva regla `calculo_sin_datos` (verbo «calcular» sin números) → la herramienta pide los datos | calculo (`calculo_sin_datos`) → «No encontré datos numéricos…» |
| 13 | ¿Quién ganó el último mundial? | **conceptual** (`llm`) | El umbral del RAG lo detuvo (score 0,33 < 0,45) | (a) El prompt del LLM aclara que los temas ajenos son `directa`. (b) Con el prompt ya corregido, el redactor **inventó** «Brasil [1]», así que una `directa` elegida por el LLM se responde **sin generar** | directa (`llm`) → `fuera_de_dominio` |
| 9, 12 | ¿Qué es un hot site? / ¿Cómo funciona un pod en Kubernetes? | conceptual (`llm`) | Correcta, pero dependía del LLM | Términos añadidos a `DOMINIO` y regla `explicativa` | conceptual por regla, sin llamada al LLM |

Las correcciones quedan cubiertas por `tests/test_classifier.py`.

## Limitación observada (no es de decisión)
En la #12 (Kubernetes) la decisión es correcta (conceptual → RAG), pero el corpus no trata Kubernetes y los fragmentos de AWS sobre plano de control y de datos superan el umbral (0,59, el mismo rango que preguntas válidas). El modelo **base** respondió de memoria. Por eso el dataset incluye 10 ejemplos `sin_respuesta`: enseñan al modelo ajustado a declarar «los fragmentos no contienen información sobre…». Ver la comparación de la Ruta 1.
