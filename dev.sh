#!/bin/sh
# Ejecuta un comando dentro de la imagen del agente usando el Ollama local (desarrollo).
#   ./dev.sh python -m app.ingest
MSYS_NO_PATHCONV=1 docker run --rm -i \
  -e OLLAMA_URL=${OLLAMA_URL:-http://host.docker.internal:11434} \
  -e CHROMA_DIR=/data/chroma -v infra-chroma:/data -e TRACE_FILE=/app/logs/traces.jsonl \
  -e MODEL_FINAL=${MODEL_FINAL:-qwen2.5:3b-instruct} \
  -e FEWSHOT_MODE=${FEWSHOT_MODE:-off} \
  -v "$(pwd -W 2>/dev/null || pwd)":/app infra-agent "$@"
