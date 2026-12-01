# Trazas «v2_fuera_dominio»

Modelo de redacción: `qwen2.5:3b-instruct` · few-shot: `off` · clasificador: 10 reglas

| # | pregunta | tipo | regla | ruta | latencia (s) |
|---|---|---|---|---|---|
| 13 | ¿Quién ganó el último mundial? | directa | `llm` | fuera_de_dominio | 2.68 |

## 13. ¿Quién ganó el último mundial?

**Respuesta:**

Eso está fuera de mi especialidad: soy un asistente de Infraestructura de TI. Puedo explicar conceptos (SLA/SLO, nube, continuidad, fiabilidad, IPv4) citando documentos, o calcular disponibilidad y downtime. Escribe /start para ver ejemplos.

<details><summary>Traza 99da2a83</summary>

```json
{
 "id": "99da2a83",
 "ts": "2026-12-01T00:20:47+00:00",
 "user": "guion-v2_fuera_dominio",
 "question": "¿Quién ganó el último mundial?",
 "steps": [
  {
   "step": "clasificar",
   "tipo": "directa",
   "regla": "llm",
   "motivo": "Pregunta sobre deportes",
   "t_ms": 2676
  }
 ],
 "tipo": "directa",
 "ruta": "fuera_de_dominio",
 "latency_s": 2.68
}
```
</details>
