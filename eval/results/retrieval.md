# Evaluación de recuperación (k = 4)

Embeddings: `bge-m3` · Base vectorial: Chroma (coseno) · Fragmentos de ~800 caracteres con solapamiento de 150

| Métrica | Valor |
|---|---|
| Preguntas | 20 |
| **Fragmento correcto en el top-4** | **19 / 20 (95%)** |
| hit@1 | 14 / 20 |
| hit@8 | 20 / 20 |
| MRR@8 | 0.810 |

| id | pregunta | fuente esperada | rango del correcto | top-4 recuperado |
|---|---|---|---|---|
| e01 | ¿Cuáles son las cinco características esenciales de la computación en la nube según NIST? | nist-sp-800-145 p.6 | 1 | nist-sp-800-145, pág. 6 (0.67)<br>nist-sp-800-145, pág. 6 (0.57)<br>nist-sp-800-145, pág. 5 (0.56)<br>nist-sp-800-145, pág. 2 (0.53) |
| e02 | ¿Qué capacidad recibe el consumidor en el modelo IaaS? | nist-sp-800-145 p.7 | 1 | nist-sp-800-145, pág. 7 (0.69)<br>nist-sp-800-145, pág. 6 (0.63)<br>nist-sp-800-145, pág. 6 (0.61)<br>nist-sp-800-145, pág. 6 (0.60) |
| e03 | ¿Cómo define NIST una nube híbrida? | nist-sp-800-145 p.7 | 5 (fuera de top-4) | nist-sp-800-145, pág. 5 (0.56)<br>nist-sp-800-145, pág. 6 (0.54)<br>nist-sp-800-145, pág. 2 (0.51)<br>nist-sp-800-145, pág. 1 (0.50) |
| e04 | ¿Qué representa el MTD en el análisis de impacto al negocio? | nist-sp-800-34r1 p.31,121 | 1 | nist-sp-800-34r1, pág. 121 (0.62)<br>nist-sp-800-34r1, pág. 31 (0.60)<br>nist-sp-800-34r1, pág. 121 (0.59)<br>nist-sp-800-34r1, pág. 31 (0.59) |
| e05 | Según NIST, ¿en qué se diferencian el RTO y el RPO? | nist-sp-800-34r1 p.31,121 | 1 | nist-sp-800-34r1, pág. 31 (0.58)<br>aws-reliability-pillar, pág. 237 (0.57)<br>aws-reliability-pillar, pág. 19 (0.56)<br>aws-reliability-pillar, pág. 18 (0.55) |
| e06 | ¿Qué diferencia un hot site de un cold site como sitio alterno? | nist-sp-800-34r1 p.36,37,61 | 1 | nist-sp-800-34r1, pág. 36 (0.68)<br>nist-sp-800-34r1, pág. 61 (0.64)<br>nist-sp-800-34r1, pág. 61 (0.64)<br>nist-sp-800-34r1, pág. 36 (0.63) |
| e07 | ¿Qué bloques de direcciones IPv4 reservó la IANA para redes privadas? | rfc1918 §3 Private Address Space | 1 | rfc1918, secc. «3 Private Address Space» (0.70)<br>rfc1918, secc. «3 Private Address Space» (0.59)<br>aws-reliability-pillar, pág. 55 (0.54)<br>rfc1918, secc. «5 Operational Considerations» (0.53) |
| e08 | ¿Qué le pasa a un datagrama IP cuando su time to live llega a cero? | rfc791 §1.4 Operation / 3.1 Internet Header Format | 2 | rfc791, secc. «3.2 Discussion» (0.69)<br>rfc791, secc. «1.4 Operation» (0.64)<br>rfc791, secc. «3.1 Internet Header Format» (0.62)<br>rfc791, secc. «3.2 Discussion» (0.61) |
| e09 | ¿Por qué es necesaria la fragmentación de datagramas en IP? | rfc791 §2.3 Function Description / 1.4 Operation | 1 | rfc791, secc. «2.3 Function Description» (0.70)<br>rfc791, secc. «2.3 Function Description» (0.68)<br>rfc791, secc. «3.2 Discussion» (0.67)<br>rfc791, secc. «3.2 Discussion» (0.66) |
| e10 | ¿Qué problema buscaba resolver el direccionamiento sin clases (CIDR)? | rfc4632 §2 History and Problem Description / 3 Classless Addressing as a Solution / Encabezado | 4 | rfc4632, secc. «4 Address Assignment and Routing Aggregation» (0.53)<br>rfc4632, secc. «11 Status Updates to CIDR Documents» (0.51)<br>rfc4632, secc. «10 Conclusions and Recommendations» (0.51)<br>rfc4632, secc. «Encabezado» (0.50) |
| e11 | ¿Qué es un error budget y qué función cumple entre desarrollo y SRE? | sre-book-embracing-risk §Forming Your Error Budget / Benefits | 1 | sre-book-embracing-risk, secc. «Benefits» (0.69)<br>sre-book-embracing-risk, secc. «Benefits» (0.67)<br>sre-book-embracing-risk, secc. «Benefits» (0.65)<br>sre-book-embracing-risk, secc. «Motivation for Error Budgets14» (0.63) |
| e12 | ¿Por qué el SRE Book dice que 100 % no es un objetivo de fiabilidad adecuado? | sre-book-embracing-risk §Benefits / Embracing Risk / Managing Risk | 1 | sre-book-embracing-risk, secc. «Benefits» (0.62)<br>sre-book-embracing-risk, secc. «Embracing Risk» (0.56)<br>sre-book-embracing-risk, secc. «Motivation for Error Budgets14» (0.54)<br>sre-book-service-level-objectives, secc. «Defining Objectives» (0.53) |
| e13 | ¿Cómo se calcula la disponibilidad agregada basada en solicitudes? | sre-book-embracing-risk §Measuring Service Risk | 1 | sre-book-embracing-risk, secc. «Measuring Service Risk» (0.64)<br>aws-reliability-pillar, pág. 16 (0.61)<br>aws-reliability-pillar, pág. 16 (0.61)<br>aws-reliability-pillar, pág. 17 (0.60) |
| e14 | ¿Qué es un SLI? | sre-book-service-level-objectives §Indicators | 1 | sre-book-service-level-objectives, secc. «Indicators» (0.64)<br>sre-book-service-level-objectives, secc. «Objectives» (0.56)<br>sre-book-service-level-objectives, secc. «Control Measures» (0.55)<br>sre-book-service-level-objectives, secc. «Indicators» (0.55) |
| e15 | ¿Qué distingue a un SLA de un SLO? | sre-book-service-level-objectives §Agreements / Objectives / Agreements in Practice | 1 | sre-book-service-level-objectives, secc. «Agreements» (0.59)<br>sre-book-service-level-objectives, secc. «Service Level Terminology» (0.57)<br>sre-book-service-level-objectives, secc. «Agreements in Practice» (0.55)<br>sre-book-service-level-objectives, secc. «Choosing Targets» (0.55) |
| e16 | ¿Qué estrategias de recuperación ante desastres describe el pilar de fiabilidad de AWS? | aws-reliability-pillar p.153,245,246,247,248 | 2 | aws-reliability-pillar, pág. 165 (0.69)<br>aws-reliability-pillar, pág. 246 (0.68)<br>aws-reliability-pillar, pág. 263 (0.68)<br>aws-reliability-pillar, pág. 260 (0.67) |
| e17 | ¿Cómo se calcula la disponibilidad de un sistema con dependencias duras según AWS? | aws-reliability-pillar p.16 | 4 | aws-reliability-pillar, pág. 17 (0.68)<br>aws-reliability-pillar, pág. 17 (0.67)<br>aws-reliability-pillar, pág. 262 (0.66)<br>aws-reliability-pillar, pág. 16 (0.66) |
| e18 | ¿Qué diferencia hay entre el plano de datos y el plano de control en AWS? | aws-reliability-pillar p.20 | 1 | aws-reliability-pillar, pág. 20 (0.71)<br>aws-reliability-pillar, pág. 203 (0.67)<br>aws-reliability-pillar, pág. 20 (0.65)<br>aws-reliability-pillar, pág. 201 (0.64) |
| e19 | ¿Cuáles son los siete pasos del proceso de planificación de contingencias de NIST SP 800-34? | nist-sp-800-34r1 p.13,14,21 | 2 | nist-sp-800-34r1, pág. 131 (0.63)<br>nist-sp-800-34r1, pág. 21 (0.63)<br>nist-sp-800-34r1, pág. 10 (0.62)<br>nist-sp-800-34r1, pág. 44 (0.60) |
| e20 | ¿Qué relación hay entre el RTO y el MTTR según AWS? | aws-reliability-pillar p.19 | 1 | aws-reliability-pillar, pág. 19 (0.68)<br>aws-reliability-pillar, pág. 237 (0.55)<br>aws-reliability-pillar, pág. 174 (0.55)<br>nist-sp-800-34r1, pág. 31 (0.55) |
