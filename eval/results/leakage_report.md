# Reporte de separación entrenamiento / evaluación

- Preguntas de entrenamiento: 105; de evaluación: 30 (eval_rag + compare10); pares comparados: 3150
- Umbrales: coseno ≥ 0.9, Jaccard de trigramas ≥ 0.5, mismos números con coseno ≥ 0.75, revisión manual ≥ 0.8
- **Fugas detectadas: 0**; pares para revisión manual: 7

## Los 15 pares más similares

| coseno | jaccard | conjunto | eval | pregunta eval | train | pregunta train | fuga |
|---|---|---|---|---|---|---|---|
| 0.870 | 0.09 | compare10 | c08 | Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad? | t33 | MTBF de 2000 horas y MTTR de 4 horas, ¿qué disponibilidad tiene? | no |
| 0.866 | 0.00 | compare10 | c08 | Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad? | t36 | Si el MTBF es 90 días y el MTTR 2 horas, ¿qué disponibilidad esperamos? | no |
| 0.861 | 0.00 | compare10 | c06 | ¿Cuánto tiempo de caída por trimestre admite un SLO de 99,9 %? | t02 | Si mi SLO es 99,99 %, ¿cuánto tiempo puedo estar caído al año? | no |
| 0.856 | 0.00 | compare10 | c07 | Tengo cuatro réplicas de 98 % en paralelo, ¿qué disponibilidad total obtengo? | t28 | ¿Qué disponibilidad obtengo con réplicas en paralelo de 99,5 % y 99 %? | no |
| 0.853 | 0.23 | compare10 | c06 | ¿Cuánto tiempo de caída por trimestre admite un SLO de 99,9 %? | t12 | ¿Cuánta caída semanal admite un SLO de 99 %? | no |
| 0.821 | 0.00 | compare10 | c08 | Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad? | t38 | MTBF 300 h, MTTR 12 h: ¿disponibilidad? | no |
| 0.808 | 0.06 | compare10 | c09 | En serie tengo un firewall de 99,95 %, un servidor de 99,9 % y una base de datos de 99,99 %: ¿disponibilidad total? | t23 | En serie un DNS de 100 % y un servidor de 99 %: ¿disponibilidad del sistema? | no |
| 0.799 | 0.00 | compare10 | c08 | Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad? | t34 | Calcula la disponibilidad con MTBF 10000 h y MTTR 8 h | no |
| 0.790 | 0.14 | compare10 | c08 | Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad? | t35 | Un disco tiene MTBF de 500 horas y MTTR de 30 minutos, ¿disponibilidad? | no |
| 0.785 | 0.00 | compare10 | c06 | ¿Cuánto tiempo de caída por trimestre admite un SLO de 99,9 %? | t08 | Si mi SLA es 99,6 % mensual, ¿cuántas horas de caída permite? | no |
| 0.771 | 0.10 | compare10 | c09 | En serie tengo un firewall de 99,95 %, un servidor de 99,9 % y una base de datos de 99,99 %: ¿disponibilidad total? | t19 | En serie: un balanceador de 99,99 % y un servidor de 99,5 %, ¿disponibilidad total? | no |
| 0.770 | 0.00 | compare10 | c06 | ¿Cuánto tiempo de caída por trimestre admite un SLO de 99,9 %? | t01 | ¿Cuánto downtime al mes permite un SLA de 99,5 %? | no |
| 0.760 | 0.00 | eval_rag | e17 | ¿Cómo se calcula la disponibilidad de un sistema con dependencias duras según AWS? | k34 | ¿Cómo define AWS la disponibilidad? | no |
| 0.751 | 0.00 | compare10 | c09 | En serie tengo un firewall de 99,95 %, un servidor de 99,9 % y una base de datos de 99,99 %: ¿disponibilidad total? | t21 | Tengo tres componentes en serie con 99 %, 99,5 % y 99,9 %, ¿cuál es la disponibilidad? | no |
| 0.734 | 0.00 | eval_rag | e14 | ¿Qué es un SLI? | k31 | ¿Cómo se usan los SLI y SLO en un ciclo de control? | no |

## Pares en revisión manual (0,80 ≤ coseno < 0,90)

- 0.870 · c08 «Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad?» ↔ t33 «MTBF de 2000 horas y MTTR de 4 horas, ¿qué disponibilidad tiene?»
- 0.866 · c08 «Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad?» ↔ t36 «Si el MTBF es 90 días y el MTTR 2 horas, ¿qué disponibilidad esperamos?»
- 0.861 · c06 «¿Cuánto tiempo de caída por trimestre admite un SLO de 99,9 %?» ↔ t02 «Si mi SLO es 99,99 %, ¿cuánto tiempo puedo estar caído al año?»
- 0.856 · c07 «Tengo cuatro réplicas de 98 % en paralelo, ¿qué disponibilidad total obtengo?» ↔ t28 «¿Qué disponibilidad obtengo con réplicas en paralelo de 99,5 % y 99 %?»
- 0.853 · c06 «¿Cuánto tiempo de caída por trimestre admite un SLO de 99,9 %?» ↔ t12 «¿Cuánta caída semanal admite un SLO de 99 %?»
- 0.821 · c08 «Un sistema tiene MTBF de 720 horas y MTTR de 3 horas, ¿cuál es su disponibilidad?» ↔ t38 «MTBF 300 h, MTTR 12 h: ¿disponibilidad?»
- 0.808 · c09 «En serie tengo un firewall de 99,95 %, un servidor de 99,9 % y una base de datos de 99,99 %: ¿disponibilidad total?» ↔ t23 «En serie un DNS de 100 % y un servidor de 99 %: ¿disponibilidad del sistema?»
