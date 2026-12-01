# InfraBot: agente de IA para Infraestructura de TI

Agente por Telegram que responde preguntas de Infraestructura de TI con **RAG citado** (documento y página o sección), ejecuta una **calculadora propia de disponibilidad/SLA** y **decide en cada consulta** qué hacer mediante una lógica escrita a mano y registrada en trazas. Las respuestas finales las redacta un **Qwen2.5-3B ajustado con QLoRA** (Ruta 1), servido en CPU con Ollama. El mismo dataset funciona como banco de **few-shot dinámico** (respaldo de la Ruta 2).

- Arquitectura y función de cada modelo: [docs/architecture.md](docs/architecture.md)
- Fuentes del corpus: [corpus/SOURCES.md](corpus/SOURCES.md)
- Criterio de comparación (declarado antes de medir): [eval/rubric.md](eval/rubric.md)
- Resultados: [eval/results/](eval/results/)

## Estructura

```
app/            agente: bot.py, agent.py (ciclo de decisión), classifier.py, rag.py, ingest.py,
                tools/sla.py (herramienta), fewshot.py, prompts.py, tracing.py, llm.py
corpus/         8 documentos públicos (NIST, AWS, Google SRE Book, RFC) + SOURCES.md
data/           train.jsonl (105 ejemplos = banco few-shot), eval_rag.jsonl (20), compare10.jsonl (10)
training/       build_dataset.py, train_chat.jsonl, finetune_qlora.ipynb (Colab), export/Modelfile
eval/           check_leakage.py, eval_retrieval.py, compare.py, rubric.md, results/
tests/          pruebas de la calculadora SLA (casos límite)
```

## Requisitos del VPS

- Ruta 1: **4 vCPU y 8 GB de RAM** como mínimo (p. ej. Hetzner CX32), Ubuntu 24.04, ~15 GB de disco.
- Memoria aproximada: `infra-ft` Q4_K_M ~2,5 GB + `bge-m3` ~1,2 GB + base ~2,5 GB (solo si el clasificador lo usa o se compara) + agente/Chroma ~0,3 GB.

## Puesta en marcha

### 1. Bot de Telegram
1. En Telegram, hablar con **@BotFather** → `/newbot` → nombre y usuario. Copiar el token.
2. (Opcional) `/setcommands` → `start - Presentación y ejemplos`.

### 2. VPS
```bash
# Docker y Compose
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER && newgrp docker

git clone <URL-del-repositorio> infra && cd infra
cp .env.example .env && nano .env        # pegar TELEGRAM_BOT_TOKEN
```

### 3. Modelo ajustado
1. Generar el dataset (ya versionado): `python -m training.build_dataset`.
2. Abrir `training/finetune_qlora.ipynb` en Google Colab (GPU T4), subir `training/train_chat.jsonl` y ejecutar todo.
3. Copiar el GGUF al VPS: `scp infra-ft-q4_k_m.gguf usuario@vps:~/infra/training/export/`

### 4. Levantar los servicios
```bash
docker compose up -d --build
docker compose exec ollama ollama pull bge-m3
docker compose exec ollama ollama pull qwen2.5:3b-instruct
docker compose exec ollama ollama create infra-ft -f /models/Modelfile
docker compose exec agent python -m app.ingest           # indexa el corpus (una vez)
docker compose restart agent
docker compose logs -f agent                             # "Bot iniciado (long polling)"
```

### 5. Verificación
```bash
docker compose exec agent pytest -q tests                # herramienta
docker compose exec agent python -m eval.check_leakage   # separación train/eval
docker compose exec agent python -m eval.eval_retrieval  # hit@4
docker compose exec agent python -m eval.compare --nombre ruta1 --a qwen2.5:3b-instruct --b infra-ft --warmup
docker compose exec agent python -m eval.compare --nombre ruta2 --a qwen2.5:3b-instruct --b qwen2.5:3b-instruct --fewshot-b tipo --warmup
```
Prueba por consola, sin Telegram: `docker compose exec -it agent python -m app.agent`.

## Separación entre entrenamiento y evaluación

Procedimiento seguido para que ninguna pregunta de evaluación ni de comparación aparezca, literal ni reformulada, en el dataset o en el banco:

1. **Orden de creación.** `data/eval_rag.jsonl` (20 preguntas) y `data/compare10.jsonl` (10) se escribieron **primero**, junto con la rúbrica. Se congelaron en el primer commit con su hash SHA-256 en `data/FROZEN.sha256`. El dataset (`training/build_dataset.py`) se escribió después, con temas y preguntas distintos.
2. **Temas excluidos.** En las preguntas conceptuales de entrenamiento no se tratan los conceptos de evaluación (las cinco características de NIST, IaaS, nube híbrida, MTD, RTO/RPO, hot/cold site, bloques RFC 1918, TTL, fragmentación, el problema de CIDR, error budget, el 100 %, la disponibilidad agregada, SLI, SLA y SLO, las estrategias de DR, las dependencias duras, los planos de datos y control, los siete pasos y RTO frente a MTTR). Tampoco los de comparación (modelos de despliegue, warm site, indicadores de usuario, TTL de DNS y BIA).
3. **Verificación automática** (`eval/check_leakage.py`). Compara los 105 × 30 pares y falla si encuentra uno de estos casos: coincidencia literal normalizada, Jaccard de trigramas de palabras ≥ 0,5, coseno `bge-m3` ≥ 0,90, o el mismo conjunto de números con coseno ≥ 0,75. Este último caso existe porque una pregunta de cálculo con otros números es otro problema, no una reformulación. Los pares con coseno entre 0,80 y 0,90 se revisan a mano. El reporte queda en `eval/results/leakage_report.md`.
4. Los ejemplos de cálculo del dataset evitan las combinaciones de la comparación (99,9 % por trimestre, 4 × 98 % en paralelo, MTBF 720/MTTR 3, firewall/servidor/BD en serie).

## Resultados obtenidos

Medidos en desarrollo (Docker Desktop, 12 hilos de CPU, sin GPU) con el modelo base. Faltan las filas del modelo ajustado y la latencia en el VPS.

| Entregable | Resultado | Archivo |
|---|---|---|
| Recuperación, k = 4 | **19 / 20** preguntas con el fragmento correcto en el top-4 (hit@1 = 14/20, MRR@8 = 0,81) | [retrieval.md](eval/results/retrieval.md) |
| Separación train/eval | **0 fugas** en 3 150 pares; 7 pares revisados a mano (cálculos con otros datos) | [leakage_report.md](eval/results/leakage_report.md), [leakage_review.md](eval/results/leakage_review.md) |
| Trazas | 13 conversaciones con el clasificador v1, 4 decisiones incorrectas y su corrección en v2 | [TRACES.md](eval/results/TRACES.md) |
| Respaldo Ruta 2: base sin ejemplos frente a base con few-shot por tipo | **50,0 % → 89,5 %** de la rúbrica automática (F + C + H); latencia promedio **18,1 s → 41,7 s** | [compare_ruta2_fewshot.md](eval/results/compare_ruta2_fewshot.md) |
| Ruta 1: base frente a `infra-ft` | pendiente del entrenamiento en Colab | `eval/results/compare_ruta1.md` |

El few-shot mejora el formato y la citación, pero cada consulta carga unos 3 ejemplos más en el contexto: en CPU eso **duplica la latencia**. El fine-tuning busca el mismo efecto sin ese costo por consulta.

## Rutas y comparación

| | Ruta 1 (principal) | Ruta 2 (respaldo) |
|---|---|---|
| Qué varía | Pesos: base frente a `infra-ft` | Prompt: sin ejemplos frente a few-shot por tipo |
| Selección | — | Por **clasificación** del tipo de pregunta (`app/fewshot.py`), rotación estable por hash de la pregunta |
| Banco/dataset | `data/train.jsonl` (105) | el mismo archivo, organizado por `tipo` |
| Costo por consulta | sin tokens extra | ~3 ejemplos adicionales en el contexto (más latencia) |
| Cambio de modelo | requiere reentrenar | el banco se reutiliza sin reentrenar |

## Reproducibilidad en desarrollo (Windows/macOS/Linux con Docker)

```bash
docker run -d --name ollama-dev -p 11434:11434 -v ollama-dev:/root/.ollama ollama/ollama
docker exec ollama-dev ollama pull bge-m3 && docker exec ollama-dev ollama pull qwen2.5:3b-instruct
docker build -t infra-agent .
./dev.sh python -m app.ingest
./dev.sh python -m app.agent
```
Nota: Chroma (SQLite) se guarda en un volumen de Docker (`infra-chroma`) y no en una carpeta montada de Windows, porque ahí la escritura de SQLite se bloquea.
