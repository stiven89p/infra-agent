"""Ejecuta un guion de conversaciones con el agente completo y resume sus trazas.

    python -m eval.run_traces --etiqueta v1

Cada conversación pasa por agent.responder() (clasificar → herramienta/RAG/directa →
redactar → verificar citas) y queda en logs/traces.jsonl. Además se escribe
eval/results/traces_<etiqueta>.md con la decisión y la respuesta de cada una.
"""
import argparse
import json
from pathlib import Path

from app import agent, classifier, config

ROOT = Path(__file__).resolve().parent.parent

GUION = [
    "Hola",
    "¿Qué es un SLO y cómo se relaciona con un SLI?",
    "¿Cuánto downtime al mes permite 99,95 %?",
    "tres servidores de 99 % en paralelo",
    "MTBF 1000 h y MTTR 4 h",
    "¿Por qué Google no busca 100 % de disponibilidad?",
    "Si estuve caído 2 horas en el mes, ¿qué disponibilidad tuve?",
    "¿Qué bloques de direcciones privadas define la RFC 1918?",
    "¿Qué es un hot site?",
    "calcula la disponibilidad",
    "99 % en serie con 99,9 % en paralelo",
    "¿Cómo funciona un pod en Kubernetes?",
    "¿Quién ganó el último mundial?",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--etiqueta", required=True)
    ap.add_argument("--solo", nargs="*", help="índices (1..N) del guion a ejecutar")
    args = ap.parse_args()
    idx = [int(i) for i in args.solo] if args.solo else range(1, len(GUION) + 1)

    out = ROOT / "eval" / "results" / f"traces_{args.etiqueta}.md"
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Trazas «{args.etiqueta}»\n\nModelo de redacción: `{config.MODEL_FINAL}` · "
                f"few-shot: `{config.FEWSHOT_MODE}` · clasificador: {len(classifier.REGLAS)} reglas\n\n")
        f.write("| # | pregunta | tipo | regla | ruta | latencia (s) |\n|---|---|---|---|---|---|\n")
        detalle = []
        for i in idx:
            q = GUION[i - 1]
            r = agent.responder(q, user=f"guion-{args.etiqueta}")
            t = r.traza
            cls = t["steps"][0]
            f.write(f"| {i} | {q} | {t['tipo']} | `{cls['regla']}` | {t.get('ruta')} | {t['latency_s']} |\n")
            detalle.append((i, q, r.texto, t))
            print(f"{i:>2} {t['tipo']:<10} {cls['regla']:<20} {t.get('ruta'):<18} {t['latency_s']:>6}s  {q}")
        for i, q, texto, t in detalle:
            f.write(f"\n## {i}. {q}\n\n**Respuesta:**\n\n{texto}\n\n<details><summary>Traza {t['id']}</summary>\n\n"
                    f"```json\n{json.dumps(t, ensure_ascii=False, indent=1)}\n```\n</details>\n")
    print("->", out)


if __name__ == "__main__":
    main()
