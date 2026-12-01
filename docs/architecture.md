# Arquitectura de InfraBot

```mermaid
flowchart LR
    U([Usuario en Telegram]) -- mensaje --> TG[(Telegram Bot API)]
    TG -- long polling getUpdates --> BOT

    subgraph VPS["VPS · Docker Compose"]
      subgraph AG["contenedor agent (Python 3.11)"]
        BOT[bot.py<br/>acción typing] --> AGENT[agent.py<br/>ciclo de decisión]
        AGENT --> CLS[classifier.py<br/>reglas en orden + respaldo LLM]
        CLS -- calculo --> SLA[tools/sla.py<br/>calculadora SLA]
        CLS -- conceptual --> RAG[rag.py<br/>top-k = 4, umbral]
        CLS -- directa --> GEN
        SLA --> GEN[redactar<br/>prompts.py + few-shot opcional]
        RAG --> GEN
        RAG <--> CH[(Chroma<br/>2 071 fragmentos)]
        AGENT --> TR[(logs/traces.jsonl)]
      end
      subgraph OL["contenedor ollama"]
        FT[infra-ft<br/>Qwen2.5-3B + QLoRA · Q4_K_M]
        BASE[qwen2.5:3b-instruct<br/>base]
        EMB[bge-m3<br/>embeddings]
      end
      GEN -- /api/chat --> FT
      CLS -. solo si ninguna regla aplica .-> BASE
      RAG -- /api/embed --> EMB
    end

    subgraph OFF["Fuera de línea"]
      CORPUS[corpus/ PDFs + RFC + SRE Book] -- ingest.py --> CH
      DS[training/build_dataset.py<br/>105 ejemplos] --> NB[Colab: Unsloth QLoRA<br/>finetune_qlora.ipynb]
      NB -- GGUF Q4_K_M --> FT
    end
```

## Función de cada modelo

| Modelo | Dónde | Función | Justificación |
|---|---|---|---|
| `infra-ft` (Qwen2.5-3B-Instruct + adaptador QLoRA, fusionado y cuantizado a Q4_K_M) | Ollama en el VPS | Redacta **todas** las respuestas finales | Requisito de la Ruta 1. El ajuste fija el formato (negrita + viñetas, citas `[n]`, `Fuentes:`, `Herramienta:`); el contenido viene de los fragmentos o de la herramienta |
| `qwen2.5:3b-instruct` (base, sin ajustar) | Ollama en el VPS | (a) Respaldo del clasificador cuando ninguna regla aplica, con salida JSON; (b) versión A de la comparación | Ya está descargado para la comparación; clasificar en tres clases no necesita el ajuste |
| `bge-m3` | Ollama en el VPS | Embeddings del corpus y de las preguntas | Multilingüe: las preguntas en español recuperan textos en inglés |

No se usa ninguna API de pago: todo corre en el VPS.

## Ciclo de decisión (`app/agent.py`)

1. **Clasificar** (`classifier.clasificar`): reglas evaluadas en orden (`vacio`, `comando`, `saludo`, `ayuda`, `calculo_mtbf`, `calculo_porcentaje`, `calculo_duracion`, `dominio`). Gana la primera que coincide. Si ninguna coincide, el modelo base devuelve `{"tipo", "motivo"}`. Si falla, se usa `conceptual` y el umbral del RAG decide.
2. **Actuar según el tipo:**
   - `calculo` → `sla.ejecutar()` (parser + validación). Si faltan datos o la entrada no es válida, se responde con el mensaje de la herramienta **sin LLM**.
   - `conceptual` → `rag.retrieve(k=4)`. Si el mejor score es menor que `RAG_MIN_SCORE`, se responde «no está en el corpus» **sin LLM**.
   - `directa` → sin contexto.
3. **Redactar** con `infra-ft` (o con few-shot si `FEWSHOT_MODE=tipo`).
4. **Verificar citas:** se detectan citas `[n]` fuera de rango y, si falta la línea `Fuentes:`, se añade a partir de los fragmentos.
5. **Traza:** cada paso (clasificación con regla y motivo, fragmentos con score, herramienta con entradas y salidas, modelo y latencia) se escribe en `logs/traces.jsonl`.
