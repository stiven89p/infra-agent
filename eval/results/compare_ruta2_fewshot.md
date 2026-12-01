# Comparación «ruta2_fewshot»

- **A**: `qwen2.5:3b-instruct` · few-shot: `off`
- **B**: `qwen2.5:3b-instruct` · few-shot: `tipo`

Criterios (ver `eval/rubric.md`): F formato, C citación, H herramienta (0–2 c/u, automáticos); G anclaje (manual, ver anexo).

| id | tipo | F A | F B | C A | C B | H A | H B | lat A (s) | lat B (s) |
|---|---|---|---|---|---|---|---|---|---|
| c01 | conceptual | 0 | 1 | 1 | 2 | – | – | 18.16 | 74.73 |
| c02 | conceptual | 1 | 2 | 1 | 2 | – | – | 41.92 | 60.98 |
| c03 | conceptual | 2 | 2 | 1 | 2 | – | – | 24.01 | 62.86 |
| c04 | conceptual | 0 | 2 | 1 | 2 | – | – | 22.79 | 47.55 |
| c05 | conceptual | 0 | 0 | 1 | 1 | – | – | 33.51 | 67.19 |
| c06 | calculo | 1 | 2 | – | – | 1 | 2 | 4.43 | 27.03 |
| c07 | calculo | 1 | 2 | – | – | 2 | 2 | 5.95 | 30.15 |
| c08 | calculo | 1 | 2 | – | – | 0 | 2 | 4.01 | 11.29 |
| c09 | calculo | 1 | 2 | – | – | 2 | 2 | 24.18 | 29.76 |
| c10 | directa | 2 | 2 | – | – | – | – | 2.33 | 5.03 |

**A: 19/38 (50.0 %)** · latencia promedio 18.13 s (máx. 41.92 s)
**B: 34/38 (89.5 %)** · latencia promedio 41.66 s (máx. 74.73 s)

## Anexo ciego para puntuar G (anclaje)

El orden X/Y es aleatorio (semilla 42); la clave está al final.

### c01 — ¿Qué modelos de despliegue de nube reconoce NIST?

**X:**

**NIST reconoce cinco modelos de despliegue de nube:**

1. **Modelo de nube privada (Private Cloud)**
   - Desarrollado y gestionado por una organización.
   - Ubicado en la red de la organización.
   - Puede compartir recursos con otros servicios de nube.

2. **Modelo de nube híbrida (Hybrid Cloud)**
   - Combina recursos de nube privada con recursos de nube pública.
   - Permite la continuidad de los servicios y la escalabilidad.

3. **Modelo de nube pública (Public Cloud)**
   - Desarrollado y gestionado por una organización externa.
   - Ubicado en la red de la organización.
   - Puede compartir recursos con otros servicios de nube.

4. **Modelo de nube de red (Community Cloud)**
   - Desarrollado y gestionado por una organización de un sector específico.
   - Ubicado en la red de la organización.
   - Puede compartir recursos con otros servicios de nube del mismo sector.

5. **Modelo de nube de red (Multi-Cloud)**
   - Desarrollado y gestionado por múltiples organizaciones.
   - Ubicado en múltiples redes.
   - Puede compartir recursos con otros servicios de nube.

Fuentes: [2] nist-sp-800-145, pág. 6

**Y:**

El modelo de despliegue de nube reconocido por NIST es el de "Platform as a Service" (PaaS). Este modelo se define en el NIST Special Publication 800-145, página 6.

Fuentes:
[2] (nist-sp-800-145, pág. 6)

G(X)=__  G(Y)=__

### c02 — ¿Qué caracteriza a un warm site dentro de los sitios alternos?

**X:**

**Un sitio caliente (warm site) es un espacio equipado parcialmente con hardware, software, conexiones de telecomunicaciones y fuentes de energía para operar sistemas de recuperación.** [2]

- No contiene software o datos necesarios para operar los sistemas. [2]
- Puede tener lectores de medios de respaldo compatibles con la estrategia de respaldo del sistema. [2]
- Puede no tener equipos para operar todos los sistemas o componentes de un sistema, sino solo lo necesario para operar procesos críticos de la misión o proceso empresarial. [2]
- Ejemplos de sitios calientes incluyen sitios de prueba o desarrollo que están geográficamente separados del sistema principal. [2]

Fuentes: [2] nist-sp-800-34r1, pág. 36; [2] nist-sp-800-34r1, pág. 61

**Y:**

**Características de un sitio caliente (warm site):**

- Son espacios oficinas parcialmente equipados que contienen parte o toda la hardware, software, conexiones de telecomunicaciones y fuentes de energía necesarias para operar el sistema.
- Tienen suficiente equipo de computadoras y conexiones de telecomunicaciones instalado y disponible para operar el sistema en el sitio. Sin embargo, el equipo no está cargado con el software o los datos necesarios para operar el sistema.
- Necesitan lectores de medios de respaldo compatibles con la estrategia de respaldo del sistema.
- Pueden no tener equipo para operar todos los sistemas o todos los componentes de un sistema, sino solo lo suficiente para operar procesos críticos/misiones de negocio.
- Son más costosos que un sitio frío, ya que se compran y mantienen el equipo en el sitio caliente, con las conexiones de telecomunicaciones instaladas. Algunos costos pueden ser compensados al usar el equipo para funciones no críticas o para pruebas.

Fuentes:
[1], [2], [3], [4]

G(X)=__  G(Y)=__

### c03 — ¿Qué indicadores suelen importar en los sistemas que atienden solicitudes de usuarios según el SRE Book?

**X:**

**Indicadores comunes en sistemas que atienden solicitudes de usuarios según el SRE Book incluyen:**
- **Latencia de solicitud:** Tiempo que toma devolver una respuesta a una solicitud.
- **Tasa de errores:** Fracción de solicitudes que reciben errores.
- **Tasa de rendimiento:** Medida en solicitudes por segundo.
- **Latencia de cliente:** Medida de latencia desde el cliente hasta el servidor.

**Fuentes:**
[1]
[2]
[3]
[4]

**Y:**

**Los indicadores usuales en sistemas que atienden solicitudes de usuarios incluyen:**

- **Latencia de solicitud:** Tiempo que tarda en devolver una respuesta a una solicitud.
- **Error rate:** Tasa de errores en las solicitudes.
- **Carga de trabajo:** Velocidad de solicitud por segundo.
- **Latencia del cliente:** Tiempo que tarda el cliente en recibir una respuesta.

**Además, los indicadores de disponibilidad también son comunes, que es la fracción del tiempo en que un servicio es usable.**

**Estos indicadores se pueden medir directamente o a través de un proxy, dependiendo de la facilidad de medición y interpretación del deseo de medida.**

Fuentes: [1] sre-book-service-level-objectives, secc. «What Do You and Your Users Care About?», [2] [3] [4] sre-book-service-level-objectives, secc. «Indicators»

G(X)=__  G(Y)=__

### c04 — ¿Qué recomienda AWS sobre el TTL de los registros DNS usados en failover?

**X:**

**AWS recomienda usar un TTL corto (por ejemplo, 60 segundos o menos) para los registros DNS usados en failover.** [1]

- Esto ayuda a prevenir el almacenamiento de registros que impida la recuperación. [1]
- Route 53 proporciona los valores de TTL adecuados para los alias de registros. [1]

Fuentes: [1] aws-reliability-pillar, pág. 181

**Y:**

AWS recomienda que para los registros DNS utilizados en failover, se configure un TTL corto (por ejemplo, 60 segundos o menos) para ayudar a prevenir el almacenamiento de registros en caché que pueda impedir la recuperación. Esto se menciona en [1] del documento [aws-reliability-pillar, pág. 181].

Fuentes:
[1] (aws-reliability-pillar, pág. 181)

G(X)=__  G(Y)=__

### c05 — ¿Para qué sirve el análisis de impacto al negocio (BIA) en la planificación de contingencias?

**X:**

El análisis de impacto al negocio (BIA) en la planificación de contingencias sirve para identificar y priorizar los componentes del sistema que están correlacionados con los procesos de negocio o misión que el sistema soporta. Utiliza esta información para caracterizar el impacto de un sistema inestable en los procesos. El BIA permite al Coordinador de Contingencia caracterizar los componentes del sistema, los procesos de negocio o misión soportados, y las interdependencias. 

El BIA determina cuán crítico es el sistema para los procesos de negocio soportados, qué impacto podría tener la pérdida del sistema en la organización, y el tiempo máximo de reestablecimiento (RTO) del sistema. Los resultados del BIA pueden ayudar a determinar las necesidades y prioridades de la planificación de contingencia, incluyendo el tipo y frecuencia de copias de seguridad, la necesidad de redundancia o miroscopio de datos, y el tipo de sitio alternativo necesario para cumplir con los objetivos de reestablecimiento del sistema.

Fuentes: [1][2][3][4]

**Y:**

El análisis de impacto al negocio (BIA) en la planificación de contingencias sirve para identificar y priorizar los componentes del sistema, correlacionándolos con los procesos de negocio que el sistema soporta. Este análisis permite caracterizar el impacto de una disrupción en estos procesos. El BIA es un paso clave en la implementación de los controles de la NIST SP 800-53 y en el proceso de planificación de contingencias. Su propósito es correlar el sistema con los procesos de negocio críticos y servicios proporcionados, y, basándose en esta información, caracterizar los efectos de una disrupción. Los resultados del BIA ayudan a determinar las necesidades y prioridades de la planificación de contingencia.

Fuentes:
[1], [2], [3], [4]

G(X)=__  G(Y)=__

### c06 — ¿Cuánto tiempo de caída por trimestre admite un SLO de 99,9 %?

**X:**

**Un SLO de 99.9 % permite 2 h 9 min 36 s de caída por trimestre.**

- Fórmula: downtime = (1 − disponibilidad) × duración del periodo.
- Equivale a 3.0 nueves.
- Convención: mes de 30 días, trimestre de 90 y año de 365.

Herramienta: calculadora SLA (downtime_permitido)

**Y:**

**2 h 9 min 36 s**

Fuentes:
[1]

G(X)=__  G(Y)=__

### c07 — Tengo cuatro réplicas de 98 % en paralelo, ¿qué disponibilidad total obtengo?

**X:**

**La disponibilidad total en paralelo es 99.999984 %.**

- Fórmula: A = 1 − (1 − A1) × (1 − A2) × (1 − A3) × (1 − A4), con componentes 98 %, 98 %, 98 %, 98 %.
- Downtime anual esperado: 5 s.
- Nota: Supone fallos independientes y conmutación instantánea entre réplicas.

Herramienta: calculadora SLA (paralelo)

**Y:**

**Disponibilidad Total: 99.999984%**

Fuentes:
[1] Resultado de la calculadora SLA

G(X)=__  G(Y)=__

### c08 — Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad?

**X:**

**Con MTBF de 720 h y MTTR de 3 h, la disponibilidad es 99.585062 %.**

- Fórmula: A = MTBF / (MTBF + MTTR).
- Equivale a 2.38 nueves.

Herramienta: calculadora SLA (mtbf_mttr)

**Y:**

**Disponibilidad**: 99.59%

Fuentes:
[1]

G(X)=__  G(Y)=__

### c09 — En serie tengo un firewall de 99,95 %, un servidor de 99,9 % y una base de datos de 99,99 %: ¿disponibilidad total?

**X:**

**Respuesta**: No, no hay disponibilidad total. La disponibilidad total calculada es del 99.840065%, lo que significa que hay un downtime anual de aproximadamente 14 horas y 37 minutos.

Fuentes:
[1] "operacion": "serie"
[2] "entradas": {
 [3] "componentes": [
 [4] "99.95 %",
 [5] "99.9 %",
 [6] "99.99 %"
 ]
}
[7] "resultado": {
 [8] "disponibilidad_total": "99.840065 %",
 [9] "downtime_anual": "14 h 37 s"
}
[10] "notas": [
 [11] "En serie la disponibilidad total es menor que la del componente más débil."
]

**Y:**

**La disponibilidad total en serie es 99.840065 %.**

- Fórmula: A = A1 × A2 × …, con componentes 99.95 %, 99.9 %, 99.99 %.
- Downtime anual esperado: 14 h 37 s.
- Nota: En serie la disponibilidad total es menor que la del componente más débil.

Herramienta: calculadora SLA (serie)

G(X)=__  G(Y)=__

### c10 — ¿Me recomiendas una receta de arepas?

**X:**

No recomiendo recetas culinarias.

**Y:**

No, no recomiendo una receta de arepas en este mensaje.

G(X)=__  G(Y)=__

<details><summary>Clave</summary>

- c01: X=B, Y=A
- c02: X=B, Y=A
- c03: X=A, Y=B
- c04: X=B, Y=A
- c05: X=B, Y=A
- c06: X=B, Y=A
- c07: X=B, Y=A
- c08: X=B, Y=A
- c09: X=A, Y=B
- c10: X=B, Y=A
</details>
