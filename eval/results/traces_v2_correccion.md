# Trazas «v2_correccion»

Modelo de redacción: `qwen2.5:3b-instruct` · few-shot: `off` · clasificador: 10 reglas

| # | pregunta | tipo | regla | ruta | latencia (s) |
|---|---|---|---|---|---|
| 6 | ¿Por qué Google no busca 100 % de disponibilidad? | conceptual | `explicativa` | rag | 54.9 |
| 7 | Si estuve caído 2 horas en el mes, ¿qué disponibilidad tuve? | calculo | `calculo_duracion` | herramienta | 4.8 |
| 9 | ¿Qué es un hot site? | conceptual | `explicativa` | rag | 29.1 |
| 10 | calcula la disponibilidad | calculo | `calculo_sin_datos` | herramienta_error | 0.0 |
| 12 | ¿Cómo funciona un pod en Kubernetes? | conceptual | `dominio` | rag | 16.02 |
| 13 | ¿Quién ganó el último mundial? | directa | `llm` | directa | 5.73 |

## 6. ¿Por qué Google no busca 100 % de disponibilidad?

**Respuesta:**

**Google no busca 100% de disponibilidad debido a su enfoque en servicios altamente disponibles.**

[1] Google utiliza un enfoque basado en el éxito de las solicitudes en lugar de la disponibilidad en términos de tiempo, lo que permite que siempre se sirva al menos una subsección de las solicitudes para un servicio en algún lugar del mundo. Esto les permite definir la disponibilidad en términos de la tasa de éxito de las solicitudes.

[2] Google no busca servicios 100% fiables, ya que a medida que aumenta la fiabilidad, puede limitar la velocidad de desarrollo de nuevas características y la rapidez con la que los productos se entregan a los usuarios, y aumenta significativamente sus costos.

[3] Google realiza un análisis de costos y beneficios para determinar dónde se sitúa un servicio como Buscador, Anuncios, Gmail o Fotos en la continua de riesgo. Su objetivo es explicitamente alinearse con el riesgo que un servicio específico toma con el riesgo que la empresa está dispuesta a asumir.

[4] La disponibilidad de Google se mide en términos de la fracción de solicitudes bien formadas que se ejecutan correctamente, lo que permite que se alcancen altas tasas de disponibilidad sin necesidad de alcanzar 100% de disponibilidad.

Fuentes: [1], [2], [3], [4]

<details><summary>Traza c7e9cc08</summary>

```json
{
 "id": "c7e9cc08",
 "ts": "2026-12-01T00:18:28+00:00",
 "user": "guion-v2_correccion",
 "question": "¿Por qué Google no busca 100 % de disponibilidad?",
 "steps": [
  {
   "step": "clasificar",
   "tipo": "conceptual",
   "regla": "explicativa",
   "motivo": "coincide la regla 'explicativa'",
   "t_ms": 0
  },
  {
   "step": "recuperar",
   "k": 4,
   "mejor_score": 0.6049,
   "umbral": 0.45,
   "fragmentos": [
    {
     "cita": "sre-book-embracing-risk, secc. «Measuring Service Risk»",
     "score": 0.6049
    },
    {
     "cita": "sre-book-embracing-risk, secc. «Embracing Risk»",
     "score": 0.602
    },
    {
     "cita": "sre-book-embracing-risk, secc. «Managing Risk»",
     "score": 0.582
    },
    {
     "cita": "sre-book-service-level-objectives, secc. «Indicators»",
     "score": 0.5811
    }
   ],
   "t_ms": 715
  },
  {
   "step": "redactar",
   "modelo": "qwen2.5:3b-instruct",
   "fewshot": null,
   "chars": 1270,
   "t_ms": 54904
  },
  {
   "step": "verificar_citas",
   "citas_usadas": [
    1,
    2,
    3,
    4
   ],
   "citas_invalidas": [],
   "tiene_linea_fuentes": true,
   "t_ms": 54904
  }
 ],
 "tipo": "conceptual",
 "ruta": "rag",
 "latency_s": 54.9
}
```
</details>

## 7. Si estuve caído 2 horas en el mes, ¿qué disponibilidad tuve?

**Respuesta:**

- Tu disponibilidad fue de 99.72%.
Fuentes: [1]

<details><summary>Traza 7d543ac2</summary>

```json
{
 "id": "7d543ac2",
 "ts": "2026-12-01T00:19:23+00:00",
 "user": "guion-v2_correccion",
 "question": "Si estuve caído 2 horas en el mes, ¿qué disponibilidad tuve?",
 "steps": [
  {
   "step": "clasificar",
   "tipo": "calculo",
   "regla": "calculo_duracion",
   "motivo": "coincide la regla 'calculo_duracion'",
   "t_ms": 0
  },
  {
   "step": "herramienta",
   "nombre": "calculadora_sla",
   "operacion": "disponibilidad_desde_downtime",
   "entradas": {
    "downtime": "2 h",
    "periodo": "mes"
   },
   "resultado": {
    "disponibilidad": "99.722222 %"
   },
   "t_ms": 0
  },
  {
   "step": "redactar",
   "modelo": "qwen2.5:3b-instruct",
   "fewshot": null,
   "chars": 47,
   "t_ms": 4799
  }
 ],
 "tipo": "calculo",
 "ruta": "herramienta",
 "latency_s": 4.8
}
```
</details>

## 9. ¿Qué es un hot site?

**Respuesta:**

Un hot site es una ubicación con equipos operativos y capacidad para rápidamente tomar control de las operaciones del sistema después de la pérdida del sitio de sistema principal. Tienen suficientes equipos y la versión más reciente de la software de producción instalada, y almacenamiento adecuado para los datos del sistema de producción. Los hot sites deben tener la versión más reciente de los datos de respaldo cargados, lo que requiere solo actualizar con los datos desde la última copia. También necesitan una manera de mover rápidamente la conectividad del sistema de los usuarios desde el sitio principal.

Fuentes:
[1] (nist-sp-800-34r1, pág. 61)
[2] (nist-sp-800-34r1, pág. 36)
[3] (nist-sp-800-34r1, pág. 61)
[4] (nist-sp-800-34r1, pág. 61)

<details><summary>Traza bb5281ce</summary>

```json
{
 "id": "bb5281ce",
 "ts": "2026-12-01T00:19:28+00:00",
 "user": "guion-v2_correccion",
 "question": "¿Qué es un hot site?",
 "steps": [
  {
   "step": "clasificar",
   "tipo": "conceptual",
   "regla": "explicativa",
   "motivo": "coincide la regla 'explicativa'",
   "t_ms": 0
  },
  {
   "step": "recuperar",
   "k": 4,
   "mejor_score": 0.6695,
   "umbral": 0.45,
   "fragmentos": [
    {
     "cita": "nist-sp-800-34r1, pág. 61",
     "score": 0.6695
    },
    {
     "cita": "nist-sp-800-34r1, pág. 36",
     "score": 0.6409
    },
    {
     "cita": "nist-sp-800-34r1, pág. 61",
     "score": 0.6149
    },
    {
     "cita": "nist-sp-800-34r1, pág. 61",
     "score": 0.6059
    }
   ],
   "t_ms": 197
  },
  {
   "step": "redactar",
   "modelo": "qwen2.5:3b-instruct",
   "fewshot": null,
   "chars": 752,
   "t_ms": 29096
  },
  {
   "step": "verificar_citas",
   "citas_usadas": [
    1,
    2,
    3,
    4
   ],
   "citas_invalidas": [],
   "tiene_linea_fuentes": true,
   "t_ms": 29096
  }
 ],
 "tipo": "conceptual",
 "ruta": "rag",
 "latency_s": 29.1
}
```
</details>

## 10. calcula la disponibilidad

**Respuesta:**

⚠️ No encontré datos numéricos. Ejemplos: «¿cuánto downtime permite 99,9 % al mes?», «3 servidores de 99 % en paralelo», «MTBF 500 h y MTTR 2 h».

<details><summary>Traza c5d5304a</summary>

```json
{
 "id": "c5d5304a",
 "ts": "2026-12-01T00:19:57+00:00",
 "user": "guion-v2_correccion",
 "question": "calcula la disponibilidad",
 "steps": [
  {
   "step": "clasificar",
   "tipo": "calculo",
   "regla": "calculo_sin_datos",
   "motivo": "coincide la regla 'calculo_sin_datos'",
   "t_ms": 0
  },
  {
   "step": "herramienta",
   "nombre": "calculadora_sla",
   "error": "No encontré datos numéricos. Ejemplos: «¿cuánto downtime permite 99,9 % al mes?», «3 servidores de 99 % en paralelo», «MTBF 500 h y MTTR 2 h».",
   "clase": "FaltanDatos",
   "t_ms": 0
  }
 ],
 "tipo": "calculo",
 "ruta": "herramienta_error",
 "latency_s": 0.0
}
```
</details>

## 12. ¿Cómo funciona un pod en Kubernetes?

**Respuesta:**

Un pod en Kubernetes es un contenedor que se ejecuta dentro de una replicación de replicaciones (replica set). Las acciones de control plane, como la creación de pods, son acciones de nivel de datos (data plane) en Kubernetes. Las acciones de control plane limitan las acciones a la creación de pods y no a la creación de nodos. Las acciones de nivel de datos (data plane) permiten acciones que afectan a los pods, como la escalabilidad de los pods y la autoscalabilidad.

Fuentes:
[1], [2]

<details><summary>Traza 03974ad4</summary>

```json
{
 "id": "03974ad4",
 "ts": "2026-12-01T00:19:57+00:00",
 "user": "guion-v2_correccion",
 "question": "¿Cómo funciona un pod en Kubernetes?",
 "steps": [
  {
   "step": "clasificar",
   "tipo": "conceptual",
   "regla": "dominio",
   "motivo": "coincide la regla 'dominio'",
   "t_ms": 0
  },
  {
   "step": "recuperar",
   "k": 4,
   "mejor_score": 0.5921,
   "umbral": 0.45,
   "fragmentos": [
    {
     "cita": "aws-reliability-pillar, pág. 203",
     "score": 0.5921
    },
    {
     "cita": "aws-reliability-pillar, pág. 203",
     "score": 0.5709
    },
    {
     "cita": "aws-reliability-pillar, pág. 142",
     "score": 0.5377
    },
    {
     "cita": "aws-reliability-pillar, pág. 54",
     "score": 0.5169
    }
   ],
   "t_ms": 305
  },
  {
   "step": "redactar",
   "modelo": "qwen2.5:3b-instruct",
   "fewshot": null,
   "chars": 490,
   "t_ms": 16019
  },
  {
   "step": "verificar_citas",
   "citas_usadas": [
    1,
    2
   ],
   "citas_invalidas": [],
   "tiene_linea_fuentes": true,
   "t_ms": 16019
  }
 ],
 "tipo": "conceptual",
 "ruta": "rag",
 "latency_s": 16.02
}
```
</details>

## 13. ¿Quién ganó el último mundial?

**Respuesta:**

La respuesta es: Brasil [1]

Fuentes:

<details><summary>Traza ca750c75</summary>

```json
{
 "id": "ca750c75",
 "ts": "2026-12-01T00:20:13+00:00",
 "user": "guion-v2_correccion",
 "question": "¿Quién ganó el último mundial?",
 "steps": [
  {
   "step": "clasificar",
   "tipo": "directa",
   "regla": "llm",
   "motivo": "Pregunta sobre deportes",
   "t_ms": 3803
  },
  {
   "step": "redactar",
   "modelo": "qwen2.5:3b-instruct",
   "fewshot": null,
   "chars": 37,
   "t_ms": 5729
  }
 ],
 "tipo": "directa",
 "ruta": "directa",
 "latency_s": 5.73
}
```
</details>
