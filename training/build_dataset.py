"""Construye el dataset de entrenamiento (= banco few-shot) a partir de especificaciones escritas a mano.

    python -m training.build_dataset

Salidas:
  data/train.jsonl          -> registro estructurado (id, tipo, pregunta, fragmentos/resultado, respuesta)
                               Es también el BANCO del few-shot dinámico (Ruta 2), organizado por "tipo".
  training/train_chat.jsonl -> mismo contenido en formato chat (system/user/assistant) para SFT,
                               construido con app.prompts, idéntico al formato de inferencia.

Tipos de ejemplo:
  conceptual     respuesta redactada a mano sobre fragmentos REALES del corpus, más 1–3 distractores
                 (como en producción, donde el RAG devuelve k=4 y no todos son relevantes)
  sin_respuesta  pregunta del área cuyo tema no está en el corpus: se enseña a decirlo, sin inventar
  calculo        la pregunta se pasa por la herramienta real; la respuesta reporta sus valores exactos
  directa        saludos, ayuda y temas fuera de dominio

IMPORTANTE (separación): este archivo se escribió DESPUÉS de congelar data/eval_rag.jsonl y
data/compare10.jsonl. eval/check_leakage.py verifica que no haya preguntas repetidas ni reformuladas.
"""
import json
import random
import re
import sys
from pathlib import Path

sys.modules.setdefault("chromadb", type(sys)("chromadb"))  # ingest no necesita Chroma aquí
from app import ingest, prompts  # noqa: E402
from app.tools import sla  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
K = 4
TOC = {"nist-sp-800-34r1": 12, "aws-reliability-pillar": 7}   # páginas de índice que se saltan

# --------------------------------------------------------------------------- conceptuales
# (id, pregunta, [regex de cada fragmento relevante], respuesta con {1},{2}... = fragmento relevante n)
CONCEPTUALES = [
    ("k01", "¿Qué significa que la nube tenga elasticidad rápida?", [r"Rapid elasticity \. Capabilities"],
     "**La elasticidad rápida permite aprovisionar y liberar capacidad rápidamente según la demanda.** {1}\n\n"
     "- Los recursos se pueden escalar hacia afuera y hacia adentro, en algunos casos de forma automática. {1}\n"
     "- Para el consumidor, la capacidad disponible suele parecer ilimitada. {1}"),
    ("k02", "¿Qué implica el servicio medido en cloud computing?", [r"Measured service\. Cloud systems"],
     "**Los sistemas en la nube controlan y optimizan el uso de recursos mediante medición.** {1}\n\n"
     "- La medición se hace a un nivel de abstracción adecuado al servicio (almacenamiento, procesamiento, ancho de banda, cuentas activas). {1}\n"
     "- El uso se puede monitorear, controlar y reportar, lo que da transparencia al proveedor y al consumidor. {1}"),
    ("k03", "En el modelo SaaS, ¿qué parte de la infraestructura administra el usuario?", [r"Software as a S ervice \(SaaS\)\. The capability"],
     "**En SaaS el usuario solo usa las aplicaciones del proveedor; no administra la infraestructura.** {1}\n\n"
     "- Las aplicaciones se acceden desde varios dispositivos, por navegador o por una interfaz de programa. {1}\n"
     "- No controla red, servidores, sistemas operativos ni almacenamiento. {1}\n"
     "- Como excepción, puede ajustar configuraciones limitadas específicas de usuario. {1}"),
    ("k04", "¿Qué se puede desplegar en una plataforma PaaS?", [r"Platform as a Service \(PaaS\)\. The capability"],
     "**PaaS permite desplegar en la infraestructura del proveedor aplicaciones creadas o adquiridas por el consumidor.** {1}\n\n"
     "- Las aplicaciones se construyen con lenguajes de programación soportados por el proveedor. {1}\n"
     "- El fragmento recuperado corta la definición, así que no detalla qué controla el consumidor."),
    ("k05", "¿De qué capas se compone una infraestructura de nube según NIST?", [r"Platform as a Service \(PaaS\)\. The capability"],
     "**La infraestructura de nube tiene una capa física y una capa de abstracción.** {1}\n\n"
     "- Es el conjunto de hardware y software que habilita las características esenciales de la nube. {1}\n"
     "- La capa física incluye los recursos de hardware: servidores, almacenamiento y red. {1}"),
    ("k06", "¿Cada cuánto deben hacerse respaldos según la guía de contingencia de NIST?", [r"3\.4\.2 Backup Methods and Offsite Storage"],
     "**Los datos del sistema deben respaldarse con regularidad, según su criticidad.** {1}\n\n"
     "- La política debe fijar la frecuencia mínima y el alcance (diario o semanal, incremental o completo). {1}\n"
     "- La frecuencia depende de la criticidad de los datos y de qué tan seguido entra información nueva. {1}"),
    ("k07", "¿Qué estrategia de respaldo sugiere NIST para sistemas de impacto alto?", [r"3\.4\.2 Backup Methods and Offsite Storage"],
     "**Para sistemas de impacto alto, NIST sugiere sistemas espejo con replicación de disco y un hot site.** {1}\n\n"
     "- Son sistemas de misión crítica cuya interrupción tendría el mayor impacto en la organización. {1}\n"
     "- Respaldo: sistemas espejo y replicación de disco; estrategia: hot site. {1}"),
    ("k08", "¿Qué es un sitio móvil en la planificación de contingencias?", [r"Mobile Sites are self-contained"],
     "**Un sitio móvil es un contenedor transportable y autónomo, equipado con lo necesario para operar el sistema.** {1}\n\n"
     "- Se adapta con el equipo de telecomunicaciones y de sistema que exigen los requisitos. {1}\n"
     "- Es una variante de los tipos básicos de sitio alterno. {1}"),
    ("k09", "¿Por qué un sitio espejo es la opción más costosa?", [r"Mobile Sites are self-contained"],
     "**El sitio espejo es una instalación totalmente redundante, idéntica a la principal, con replicación en tiempo real.** {1}\n\n"
     "- Es la opción más cara, pero asegura prácticamente un 100 % de disponibilidad. {1}\n"
     "- Las opciones de sitio alterno difieren en costo y en tiempo de puesta en marcha. {1}"),
    ("k10", "¿Qué deben considerar los métodos de respaldo y recuperación de un sistema?", [r"Backup and recovery methods and strategies are a means"],
     "**Deben responder a los impactos y tiempos de caída tolerables identificados en el BIA.** {1}\n\n"
     "- Se integran a la arquitectura del sistema desde la fase de desarrollo/adquisición del SDLC. {1}\n"
     "- La elección depende del incidente, del tipo de sistema, del nivel de impacto FIPS 199 y de los requisitos operativos. {1}\n"
     "- Pueden incluir contratos con proveedores de sitios alternos y acuerdos recíprocos con otras organizaciones. {1}"),
    ("k11", "¿Con qué frecuencia debe entrenarse al personal del plan de contingencia?", [r"Training should be\s+provided at least annually"],
     "**El entrenamiento debe darse al menos una vez al año.** {1}\n\n"
     "- Se enfoca en familiarizar al personal con sus roles en el ISCP y en las habilidades para cumplirlos. {1}\n"
     "- Quien asuma un rol nuevo en el ISCP debe recibir entrenamiento poco después. {1}"),
    ("k12", "¿Qué temas debe cubrir el entrenamiento del personal de recuperación?", [r"Reconstitution Phases\); and"],
     "**El personal debe poder ejecutar sus roles de recuperación sin depender del documento del plan.** {1}\n\n"
     "- Temas: propósito del plan, coordinación entre equipos, procedimientos de reporte y requisitos de seguridad. {1}\n"
     "- También los procesos de cada equipo y las responsabilidades individuales en las fases de activación, recuperación y reconstitución. {1}"),
    ("k13", "¿Qué fases tiene la estructura de un plan de contingencia de sistemas?", [r"Figure 4-1: Contingency Plan Structure"],
     "**El plan se organiza en información de soporte, tres fases operativas y apéndices.** {1}\n\n"
     "- Activación y notificación: criterios de activación, procedimientos de notificación y evaluación de la interrupción. {1}\n"
     "- Recuperación: secuencia de actividades, procedimientos, escalamiento y notificaciones. {1}\n"
     "- Reconstitución: procesamiento concurrente, pruebas, notificaciones, limpieza, respaldo y documentación. {1}"),
    ("k14", "¿Qué ventajas y desventajas tiene el respaldo diferencial?", [r"differential backups take longer"],
     "**El respaldo diferencial necesita menos medios para restaurar, pero tarda más en ejecutarse que el incremental.** {1}\n\n"
     "- Para restaurar basta con el último completo y el último diferencial. {1}\n"
     "- Su duración crece cada día hasta el siguiente respaldo completo. {1}\n"
     "- Se pueden combinar: completo el fin de semana y diferenciales cada noche. {1}"),
    ("k15", "¿En qué se diferencia un respaldo completo de uno incremental?", [r"An incremental backup captures files"],
     "**El completo copia todo lo seleccionado; el incremental solo lo creado o cambiado desde el último respaldo.** {1}\n\n"
     "- Completo: localizar archivos es simple, pero puede tardar mucho y ocupar almacenamiento innecesario. {1}\n"
     "- Incremental: usa mejor los medios de almacenamiento y reduce el tiempo de respaldo. {1}"),
    ("k16", "¿Con qué otros planes se coordina el ISCP?", [r"The ISCP\s+may be prepared in coordination"],
     "**El ISCP puede prepararse en coordinación con la recuperación ante desastres, el COOP o la continuidad del negocio.** {1}\n\n"
     "- Esto aplica en la medida en que el sistema sea necesario para una capacidad requerida en esos eventos. {1}\n"
     "- La guía es consistente con NIST SP 800-53 y FIPS 199. {1}"),
    ("k17", "¿Qué beneficios obtiene una empresa al usar direccionamiento privado?", [r"The obvious advantage of using private"],
     "**El direccionamiento privado conserva el espacio global y da flexibilidad de diseño a la empresa.** {1}\n\n"
     "- Evita usar direcciones globalmente únicas donde no se necesitan. {1}\n"
     "- La empresa dispone de más espacio de direcciones del que obtendría del pool global. {1}\n"
     "- Facilita esquemas de direccionamiento convenientes y un crecimiento más sencillo. {1}"),
    ("k18", "¿Por qué la RFC 1918 clasifica los hosts de una empresa en categorías?", [r"Hosts within enterprises that use IP can be partitioned"],
     "**Para distinguir qué hosts necesitan direcciones globalmente únicas y cuáles no.** {1}\n\n"
     "- Los registros exigían cada vez más justificación para asignar direcciones, para extender la vida de IPv4. {1}\n"
     "- Categoría 1: hosts sin acceso a otras empresas ni a Internet; pueden usar direcciones únicas solo dentro de la empresa. {1}"),
    ("k19", "¿Qué indica el campo IHL del encabezado IPv4?", [r"Internet Header Length is the length"],
     "**El IHL indica la longitud del encabezado IP en palabras de 32 bits.** {1}\n\n"
     "- Por eso apunta al inicio de los datos. {1}\n"
     "- El valor mínimo de un encabezado correcto es 5 (20 octetos). {1}\n"
     "- El campo Version, de 4 bits, indica el formato; la RFC describe la versión 4. {1}"),
    ("k20", "¿Para qué sirve el campo Type of Service en IP?", [r"The Type of Service provides an indication"],
     "**Type of Service indica los parámetros abstractos de calidad de servicio deseados.** {1}\n\n"
     "- Guía la selección de parámetros reales al transmitir por una red concreta. {1}\n"
     "- Algunas redes ofrecen precedencia y priorizan el tráfico más importante bajo carga. {1}\n"
     "- La elección principal es un balance entre bajo retardo, alta fiabilidad y alto throughput. {1}"),
    ("k21", "¿Qué verifica el header checksum de un datagrama IP?", [r"The Header Checksum provides a verification"],
     "**El header checksum verifica que la información usada para procesar el datagrama se transmitió correctamente.** {1}\n\n"
     "- Cubre el encabezado; los datos pueden contener errores. {1}\n"
     "- Las opciones IP aportan funciones de control como marcas de tiempo, seguridad y enrutamiento especial. {1}"),
    ("k22", "¿Qué tamaños de bloque permite la notación de prefijos CIDR?", [r"192\.168\.99\.0/24"],
     "**Con prefijos explícitos se puede describir cualquier bloque potencia de dos, de 1 a 2^32 direcciones.** {1}\n\n"
     "- Antes solo existían tres tamaños de red (clases). {1}\n"
     "- Ejemplo: 192.168.99.0/24 tiene los 24 bits más significativos como red. {1}\n"
     "- La IANA asigna a los registros regionales bloques contiguos de 2^24 direcciones (/8). {1}"),
    ("k23", "¿Por qué AWS recomienda escalar horizontalmente?", [r"Scale horizontally to increase aggregate"],
     "**Escalar horizontalmente reduce el impacto de un fallo individual sobre la carga total.** {1}\n\n"
     "- Se reemplaza un recurso grande por varios pequeños sin un punto de fallo común. {1}\n"
     "- Junto con 'dejar de adivinar la capacidad', evita la saturación ajustando recursos a la demanda. {1}"),
    ("k24", "¿Qué tensiones típicas surgen entre desarrolladores y SRE?", [r"The following list presents some typical tensions"],
     "**Hay tensión entre la velocidad de cambio y la fiabilidad, agravada por la asimetría de información.** {1}\n\n"
     "- Los desarrolladores conocen mejor el esfuerzo de escribir y liberar código; SRE conoce mejor la fiabilidad del servicio. {1}\n"
     "- Un ejemplo es la tolerancia a fallos del software: muy poca da un producto frágil. {1}"),
    ("k25", "¿Qué factores definen el nivel de disponibilidad objetivo de un servicio de consumo?", [r"The target level of availability for a given Google"],
     "**El objetivo depende de la función del servicio y de su posición en el mercado.** {1}\n\n"
     "- Qué nivel esperan los usuarios y si el servicio está ligado a ingresos. {1}\n"
     "- Si es pago o gratuito, y qué nivel ofrecen los competidores. {1}\n"
     "- Si está dirigido a consumidores o a empresas. {1}"),
    ("k26", "¿Cómo influye el costo al fijar un objetivo de disponibilidad?", [r"Cost is often the key factor"],
     "**El costo suele ser el factor clave: se compara lo que cuesta un nueve más con lo que aporta.** {1}\n\n"
     "- Pregunta: ¿cuánto aumentarían los ingresos con un nueve adicional? {1}\n"
     "- ¿Ese ingreso compensa el costo de alcanzar ese nivel? {1}\n"
     "- El ejemplo analiza pasar de 99,9 % a 99,99 %. {1}"),
    ("k27", "¿Por qué la infraestructura de frontend de Google necesita fiabilidad muy alta?", [r"## Example: Frontend infrastructure"],
     "**Porque es el punto donde terminan las conexiones de los usuarios y su falla es visible de inmediato.** {1}\n\n"
     "- Incluye proxies inversos y balanceadores cerca del borde de la red. {1}\n"
     "- A diferencia de los servicios de consumo, no puede ocultar la falta de fiabilidad de los backends. {1}"),
    ("k28", "¿Qué recomendaciones da el SRE Book para elegir objetivos de SLO?", [r"pick a target based on current"],
     "**No es una decisión solo técnica; hay lecciones para hacerla más productiva.** {1}\n\n"
     "- No elegir el objetivo según el desempeño actual. {1}\n"
     "- Mantenerlo simple: las agregaciones complicadas ocultan cambios. {1}\n"
     "- Evitar absolutos como 'siempre disponible' o escalar 'infinitamente'. {1}"),
    ("k29", "¿Cuántos SLO debería tener un servicio?", [r"Have as few SLOs as possible"],
     "**Tan pocos como sea posible, pero suficientes para cubrir bien los atributos del sistema.** {1}\n\n"
     "- Pedir ideales absolutos hace el sistema lento de construir y caro de operar. {1}\n"
     "- Suele resultar mejor de lo que los usuarios necesitan. {1}"),
    ("k30", "¿Qué riesgo tiene que los usuarios sobreestimen la disponibilidad de un servicio?", [r"over-reliance on the service"],
     "**Puede generar dependencia excesiva del servicio, como ocurrió con Chubby.** {1}\n\n"
     "- Los usuarios forman sus propias creencias sobre el desempeño, a veces distintas de las del equipo que lo opera. {1}\n"
     "- También existe el caso contrario: subestimarlo y no usarlo. {1}\n"
     "- Chubby es el servicio de locks de Google, con réplicas en distintas regiones. {1}"),
    ("k31", "¿Cómo se usan los SLI y SLO en un ciclo de control?", [r"## Control Measures"],
     "**Se monitorean los SLI, se comparan con los SLO y se actúa si hace falta.** {1}\n\n"
     "- 1) medir los SLI; 2) compararlos con los SLO; 3) decidir qué hacer; 4) ejecutar la acción. {1}\n"
     "- Ejemplo: si la latencia va a incumplir el SLO, se prueba si los servidores están limitados por CPU y se agregan más. {1}\n"
     "- Sin SLO no se sabría si actuar ni cuándo. {1}"),
    ("k32", "¿Por qué conviene tener un SLO interno más estricto que el publicado?", [r"Keep a safety margin"],
     "**Un margen de seguridad da tiempo para responder antes de que los problemas sean visibles.** {1}\n\n"
     "- Permite reimplementaciones que sacrifican desempeño por costo o mantenibilidad sin decepcionar a los usuarios. {1}\n"
     "- Tampoco conviene superar mucho el SLO: los usuarios se acostumbran al desempeño real. {1}"),
    ("k33", "¿Qué papel tiene SRE al redactar un SLA?", [r"## Agreements in Practice"],
     "**SRE ayuda a negocio y legal a entender la probabilidad y dificultad de cumplir los SLO del SLA.** {1}\n\n"
     "- Negocio y legal eligen las consecuencias y penalizaciones por incumplimiento. {1}\n"
     "- Conviene ser conservador en lo que se anuncia: los SLA son difíciles de cambiar. {1}\n"
     "- Cuando se habla de 'violación de SLA' casi siempre se refiere a un SLO incumplido. {1}"),
    ("k34", "¿Cómo define AWS la disponibilidad?", [r"Availability \(also known as service availability\)"],
     "**Es el porcentaje de tiempo en que una carga de trabajo está disponible para su uso.** {1}\n\n"
     "- Disponible significa que cumple su función acordada con éxito cuando se requiere. {1}\n"
     "- Se calcula sobre un periodo: un mes, un año o los últimos tres años. {1}\n"
     "- Es a la vez una métrica de resiliencia y un objetivo. {1}"),
    ("k35", "¿Cómo estimar la disponibilidad de una dependencia que no la publica?", [r"MTBF is 150 days"],
     "**Se puede estimar a partir del MTBF y del MTTR.** {1}\n\n"
     "- Ejemplo: MTBF de 150 días y MTTR de 1 hora da cerca de 99,97 %. {1}\n"
     "- AWS remite a 'Availability and Beyond' para profundizar. {1}"),
    ("k36", "¿Qué características tienen las conexiones entre zonas de disponibilidad de AWS?", [r"synchronous replication between zones"],
     "**Las zonas de una región se conectan con redes de alto ancho de banda y baja latencia, totalmente redundantes.** {1}\n\n"
     "- Usan fibra metropolitana dedicada; todo el tráfico entre zonas va cifrado. {1}\n"
     "- El desempeño alcanza para replicación síncrona. {1}\n"
     "- Las zonas aíslan fallos como cortes de energía o desastres naturales. {1}"),
    ("k37", "¿Por qué AWS mide los percentiles altos de latencia y no solo el promedio?", [r"99\.9th and 99\.99th percentile"],
     "**Porque aunque una de cada 1.000 o 10.000 solicitudes sea lenta, sigue siendo una mala experiencia.** {1}\n\n"
     "- AWS registra latencia, errores y disponibilidad por solicitud y por dependencia. {1}\n"
     "- Se fija en valores atípicos como los percentiles 99,9 y 99,99. {1}\n"
     "- Las alertas deben estar desacopladas del sistema monitoreado. {1}"),
    ("k38", "¿Qué buenas prácticas propone AWS para interacciones en sistemas distribuidos que mitiguen fallos?", [r"REL05-BP01 Implement graceful degradation to transform"],
     "**AWS propone siete prácticas (REL05) que mejoran el MTTR y el MTBF.** {1}\n\n"
     "- Degradación elegante para convertir dependencias duras en blandas y throttling de solicitudes. {1}\n"
     "- Controlar los reintentos, fallar rápido, limitar colas y fijar timeouts en los clientes. {1}\n"
     "- Hacer los sistemas stateless donde se pueda e implementar palancas de emergencia. {1}"),
    ("k39", "¿Qué aporta desplegar en varias zonas de disponibilidad?", [r"Deploying your workload across multiple Availability Zones"],
     "**Aísla los problemas en una zona y usa la redundancia de las demás para seguir atendiendo.** {1}\n\n"
     "- Es parte de una estrategia de alta disponibilidad. {1}\n"
     "- En servicios administrados como S3 o DynamoDB, el cliente sigue siendo responsable del respaldo, versionado y replicación de sus datos. {1}"),
    ("k40", "¿Por qué AWS recomienda que los servicios sean stateless para recuperarse de fallos?", [r"Failures can occur in hardware, software"],
     "**Porque así reiniciar o reemplazar el recurso no causa pérdida de datos ni de disponibilidad.** {1}\n\n"
     "- En la nube se puede reemplazar el recurso completo como parte del reinicio. {1}\n"
     "- Los fallos pueden ocurrir en hardware, software, comunicaciones y operaciones. {1}\n"
     "- El mismo enfoque de reintento aplica a timeouts de red y a errores de dependencias. {1}"),
    ("k41", "¿Cómo se relacionan otros pilares de Well-Architected con la fiabilidad?", [r"achieve static stability, or to rely on automatic scaling"],
     "**Varios pilares abordan aspectos de la fiabilidad, aunque el documento se centra en la resiliencia.** {1}\n\n"
     "- Seguridad: evitar daños a datos o infraestructura, p. ej. cifrando respaldos. {1}\n"
     "- Eficiencia de desempeño: diseñar para tasas máximas de solicitudes y baja latencia. {1}\n"
     "- Optimización de costos: decidir entre estabilidad estática y autoescalado. {1}"),
    ("k42", "¿Cuándo es preferible un respaldo completo semanal combinado con diferenciales?",
     [r"differential backups take longer", r"An incremental backup captures files"],
     "**Cuando se busca equilibrar el tiempo de respaldo y la facilidad de restauración.** {1}\n\n"
     "- El completo facilita encontrar archivos, pero es lento y consume almacenamiento. {2}\n"
     "- El diferencial necesita solo el último completo y el último diferencial para restaurar. {1}\n"
     "- NIST da como ejemplo completo el fin de semana y diferencial cada noche. {1}"),
]

# --------------------------------------------------------------------------- sin respuesta en el corpus
SIN_RESPUESTA = [
    ("n01", "¿Cómo funciona un pod en Kubernetes?", "los pods de Kubernetes"),
    ("n02", "¿Cómo se configura una VLAN con etiquetado 802.1Q en un switch?", "la configuración de VLAN 802.1Q"),
    ("n03", "¿Qué exige la certificación Tier III del Uptime Institute?", "la certificación Tier III del Uptime Institute"),
    ("n04", "¿Cómo se calcula la paridad en un arreglo RAID 5?", "el cálculo de paridad en RAID 5"),
    ("n05", "¿Qué es un área stub en OSPF?", "las áreas stub de OSPF"),
    ("n06", "¿Cómo funciona la autoconfiguración SLAAC en IPv6?", "SLAAC en IPv6"),
    ("n07", "¿Qué hace vMotion en VMware?", "vMotion de VMware"),
    ("n08", "¿Qué procesos define ITIL para la gestión de cambios?", "la gestión de cambios en ITIL"),
    ("n09", "¿Cómo firma DNSSEC las zonas DNS?", "DNSSEC"),
    ("n10", "¿Qué diferencia hay entre Ceph y GlusterFS?", "Ceph y GlusterFS"),
]

# --------------------------------------------------------------------------- directas
DIRECTAS = [
    ("d01", "Hola", "¡Hola! Soy InfraBot. Pregúntame sobre infraestructura de TI o pídeme un cálculo de disponibilidad o SLA."),
    ("d02", "buenas tardes", "¡Buenas tardes! ¿En qué tema de infraestructura de TI te ayudo hoy?"),
    ("d03", "gracias!", "¡Con gusto! Si tienes otra duda de infraestructura o un cálculo de SLA, aquí estoy."),
    ("d04", "¿Qué puedes hacer?", "Respondo preguntas de infraestructura de TI citando documentos verificables (NIST, AWS, SRE Book, RFC) y calculo disponibilidad: downtime permitido, serie, paralelo y MTBF/MTTR."),
    ("d05", "¿Quién eres?", "Soy InfraBot, un asistente de Infraestructura de TI que responde con un corpus de documentos técnicos y una calculadora de SLA."),
    ("d06", "¿Cómo te uso?", "Escríbeme una pregunta conceptual (p. ej. «¿qué es un SLO?») o un cálculo (p. ej. «downtime anual de 99,95 %»). Cito las fuentes de cada respuesta."),
    ("d07", "¿Quién ganó el último mundial de fútbol?", "Eso está fuera de mi especialidad: solo respondo sobre infraestructura de TI y cálculos de disponibilidad."),
    ("d08", "Cuéntame un chiste", "Prefiero dejar los chistes a otros 🙂. Puedo ayudarte con infraestructura de TI o con un cálculo de SLA."),
    ("d09", "¿Qué tiempo hará mañana en Bogotá?", "No tengo información meteorológica; solo respondo sobre infraestructura de TI y disponibilidad de servicios."),
    ("d10", "Escríbeme un poema de amor", "Eso está fuera de mi alcance: soy un asistente de Infraestructura de TI. ¿Te ayudo con algún tema del curso?"),
    ("d11", "¿Cuál es la capital de Australia?", "Esa pregunta está fuera de mi dominio; respondo sobre infraestructura de TI, nube, continuidad y SLA."),
    ("d12", "ok", "Perfecto. Cuando quieras, envíame tu pregunta de infraestructura o un cálculo de disponibilidad."),
    ("d13", "adiós", "¡Hasta luego! Vuelve cuando necesites ayuda con infraestructura de TI."),
    ("d14", "¿Me ayudas con mi tarea de historia?", "No puedo ayudarte con historia; mi especialidad es la infraestructura de TI. ¿Hay algo de ese tema en lo que te sirva?"),
    ("d15", "¿Cuál es tu película favorita?", "No tengo preferencias personales; soy un asistente de Infraestructura de TI. ¿Te ayudo con un SLA o un concepto de nube?"),
]

# --------------------------------------------------------------------------- cálculo (preguntas; la herramienta da los números)
PER_TXT = {"dia": "al día", "semana": "por semana", "mes": "al mes", "trimestre": "por trimestre", "año": "al año"}
CALCULOS = [
    "¿Cuánto downtime al mes permite un SLA de 99,5 %?",
    "Si mi SLO es 99,99 %, ¿cuánto tiempo puedo estar caído al año?",
    "Calcula el tiempo fuera de servicio permitido para 99,95 % de disponibilidad por semana",
    "¿Qué presupuesto de caída al día deja un objetivo de 99,9 %?",
    "Dame la tabla de downtime para 99,999 %",
    "¿Cuántos minutos al mes de caída tolera un 98 % de disponibilidad?",
    "Downtime anual permitido con 97,5 %",
    "Si mi SLA es 99,6 % mensual, ¿cuántas horas de caída permite?",
    "Si prometo 99,8 % al cliente, ¿cuánta caída mensual puedo tener?",
    "Tabla de tiempo de inactividad permitido para 99,25 %",
    "¿Cuánto downtime permite el 100 % de disponibilidad al año?",
    "¿Cuánta caída semanal admite un SLO de 99 %?",
    "Mi servicio estuvo caído 90 minutos este mes, ¿qué disponibilidad tuvo?",
    "Si acumulamos 6 horas de caída en el año, ¿qué disponibilidad logramos?",
    "Con 30 minutos de downtime en una semana, ¿cuál fue la disponibilidad?",
    "Tuvimos 15 minutos de caída hoy, ¿qué disponibilidad diaria es esa?",
    "¿Qué disponibilidad trimestral corresponde a 4 horas de caída en el trimestre?",
    "El mes pasado hubo 2 horas de downtime, ¿qué porcentaje de disponibilidad es?",
    "En serie: un balanceador de 99,99 % y un servidor de 99,5 %, ¿disponibilidad total?",
    "Calcula la disponibilidad en serie de una app de 99,9 % y una base de datos de 99,95 %",
    "Tengo tres componentes en serie con 99 %, 99,5 % y 99,9 %, ¿cuál es la disponibilidad?",
    "¿Qué disponibilidad tiene una cadena de 99,9 %, 99,9 % y 99,9 %?",
    "En serie un DNS de 100 % y un servidor de 99 %: ¿disponibilidad del sistema?",
    "Disponibilidad en serie de dos enlaces de 99,7 % y 99,8 %",
    "Un router de 99,95 % en serie con un switch de 99,98 %, ¿cuánto da?",
    "Dos servidores de 99 % en paralelo, ¿qué disponibilidad dan?",
    "Tres nodos de 95 % en paralelo",
    "¿Qué disponibilidad obtengo con réplicas en paralelo de 99,5 % y 99 %?",
    "Calcula la disponibilidad de dos enlaces redundantes de 99,9 % en paralelo",
    "Cinco instancias de 90 % en paralelo, ¿disponibilidad total?",
    "Dos fuentes de poder de 99,99 % en paralelo, ¿qué disponibilidad dan juntas?",
    "En paralelo tengo un enlace de 98 % y otro de 97 %, ¿qué disponibilidad combinada logro?",
    "MTBF de 2000 horas y MTTR de 4 horas, ¿qué disponibilidad tiene?",
    "Calcula la disponibilidad con MTBF 10000 h y MTTR 8 h",
    "Un disco tiene MTBF de 500 horas y MTTR de 30 minutos, ¿disponibilidad?",
    "Si el MTBF es 90 días y el MTTR 2 horas, ¿qué disponibilidad esperamos?",
    "Con MTBF de 1500 h y MTTR de 1,5 h, ¿cuántos nueves tengo?",
    "MTBF 300 h, MTTR 12 h: ¿disponibilidad?",
]


def respuesta_calculo(r: dict) -> str:
    op, e, res, notas = r["operacion"], r["entradas"], r["resultado"], r["notas"]
    pie = f"\n\nHerramienta: calculadora SLA ({op})"
    nota = f"\n- Nota: {notas[0]}" if notas else ""
    if op == "downtime_permitido":
        tabla, nueves = res["downtime_permitido"], res["nueves"]
        n_txt = f"{nueves} nueves" if nueves is not None else "infinitos nueves (100 %)"
        if e["periodo"] != "todos":
            p = e["periodo"]
            return (f"**Un objetivo de {e['disponibilidad']} permite {tabla[p]} de caída {PER_TXT[p]}.**\n\n"
                    f"- Fórmula: downtime = (1 − disponibilidad) × duración del periodo.\n"
                    f"- Equivale a {n_txt}.\n"
                    f"- Convención: mes de 30 días, trimestre de 90 y año de 365.{nota}{pie}")
        return (f"**Downtime permitido para {e['disponibilidad']} ({n_txt}):**\n\n"
                f"- Por día: {tabla['dia']}; por semana: {tabla['semana']}.\n"
                f"- Por mes: {tabla['mes']}; por trimestre: {tabla['trimestre']}.\n"
                f"- Por año: {tabla['año']}.\n"
                f"- Fórmula: downtime = (1 − disponibilidad) × duración del periodo.{nota}{pie}")
    if op == "disponibilidad_desde_downtime":
        return (f"**{e['downtime']} de caída en un {e['periodo']} equivale a {res['disponibilidad']} de disponibilidad.**\n\n"
                f"- Fórmula: disponibilidad = (1 − downtime / duración del periodo) × 100.\n"
                f"- Periodo: {e['periodo']} (mes de 30 días, año de 365).{nota}{pie}")
    if op in ("serie", "paralelo"):
        comps = ", ".join(e["componentes"])
        formula = "A = A1 × A2 × …" if op == "serie" else "A = 1 − (1 − A1) × (1 − A2) × …"
        return (f"**La disponibilidad total en {op} es {res['disponibilidad_total']}.**\n\n"
                f"- Fórmula: {formula}, con componentes {comps}.\n"
                f"- Downtime anual esperado: {res['downtime_anual']}.{nota}{pie}")
    if op == "mtbf_mttr":
        n = res["nueves"]
        return (f"**Con MTBF de {e['MTBF_h']:g} h y MTTR de {e['MTTR_h']:g} h, la disponibilidad es {res['disponibilidad']}.**\n\n"
                f"- Fórmula: A = MTBF / (MTBF + MTTR).\n"
                f"- Equivale a {n if n is not None else 'infinitos'} nueves.{nota}{pie}")
    raise ValueError(op)


# --------------------------------------------------------------------------- utilidades
def _frags():
    out = []
    for t, m in ingest.cargar_fragmentos():
        if m["pagina"] and m["pagina"] < TOC.get(m["doc"], 0):
            continue
        out.append({"texto": t, "cita": m["cita"], "doc": m["doc"]})
    return out


def _buscar(frags, rx):
    for f in frags:
        if re.search(rx, f["texto"]):
            return f
    raise SystemExit(f"Ningún fragmento coincide con {rx!r}")


def _contexto(frags, relevantes, seed):
    """Mezcla los fragmentos relevantes con distractores de OTROS documentos hasta completar K."""
    rnd = random.Random(seed)
    docs = {f["doc"] for f in relevantes}
    pool = [f for f in frags if f["doc"] not in docs]
    distract = rnd.sample(pool, K - len(relevantes))
    todos = relevantes + distract
    rnd.shuffle(todos)
    posicion = {id(f): todos.index(f) + 1 for f in relevantes}
    return todos, [posicion[id(f)] for f in relevantes]


def _limpio(f):
    return {"texto": f["texto"], "cita": f["cita"]}


def construir():
    frags = _frags()
    rows = []
    for ident, preg, rxs, plantilla in CONCEPTUALES:
        rel = [_buscar(frags, rx) for rx in rxs]
        ctx, pos = _contexto(frags, rel, ident)
        cuerpo = plantilla
        for i, p in enumerate(pos, start=1):
            cuerpo = cuerpo.replace("{" + str(i) + "}", f"[{p}]")
        usadas = sorted(set(pos))
        cuerpo += "\n\nFuentes: " + "; ".join(f"[{p}] {ctx[p - 1]['cita']}" for p in usadas)
        rows.append({"id": ident, "tipo": "conceptual", "pregunta": preg,
                     "fragmentos": [_limpio(f) for f in ctx], "respuesta": cuerpo})

    for ident, preg, tema in SIN_RESPUESTA:
        rnd = random.Random(ident)
        ctx = rnd.sample(frags, K)
        docs = ", ".join(sorted({f["doc"] for f in ctx}))
        rows.append({"id": ident, "tipo": "conceptual", "subtipo": "sin_respuesta", "pregunta": preg,
                     "fragmentos": [_limpio(f) for f in ctx],
                     "respuesta": (f"**Los fragmentos recuperados no contienen información sobre {tema}.**\n\n"
                                   f"- Los fragmentos tratan otros temas ({docs}).\n"
                                   f"- Para no inventar, no respondo con conocimiento externo; "
                                   f"consulta una fuente específica sobre {tema}.")})

    for i, preg in enumerate(CALCULOS, start=1):
        r = sla.ejecutar(preg)
        rows.append({"id": f"t{i:02d}", "tipo": "calculo", "pregunta": preg,
                     "resultado": r, "respuesta": respuesta_calculo(r)})

    for ident, preg, resp in DIRECTAS:
        rows.append({"id": ident, "tipo": "directa", "pregunta": preg, "respuesta": resp})
    return rows


def main():
    rows = construir()
    with open(ROOT / "data" / "train.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(ROOT / "training" / "train_chat.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            user = prompts.mensaje_usuario(r["tipo"], r["pregunta"], r.get("fragmentos"), r.get("resultado"))
            f.write(json.dumps({"id": r["id"], "messages": [
                {"role": "system", "content": prompts.SYSTEM_PROMPT},
                {"role": "user", "content": user},
                {"role": "assistant", "content": r["respuesta"]},
            ]}, ensure_ascii=False) + "\n")
    from collections import Counter
    print(len(rows), "ejemplos:", dict(Counter(r.get("subtipo", r["tipo"]) for r in rows)))


if __name__ == "__main__":
    main()
