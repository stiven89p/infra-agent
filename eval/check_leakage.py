"""Verifica la separación entre el dataset/banco y los conjuntos de evaluación.

    python -m eval.check_leakage          (requiere Ollama con bge-m3)

Compara cada pregunta de data/train.jsonl con cada pregunta de data/eval_rag.jsonl
y data/compare10.jsonl. Un par es FUGA si cumple cualquiera de estas condiciones:
  1. Coincidencia literal (texto normalizado: minúsculas, sin tildes ni signos).
  2. Solapamiento léxico: Jaccard de trigramas de palabras >= 0.5.
  3. Reformulación semántica: similitud coseno bge-m3 >= 0.90.
  4. Cálculo con los mismos datos: coseno >= 0.75 y el mismo conjunto de números.
     (Una pregunta de cálculo con otros números es otro problema, no una reformulación.)
Los pares con coseno entre 0.80 y 0.90 se listan para revisión manual en el reporte.
Termina con código 1 si hay alguna fuga.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

from app import llm

ROOT = Path(__file__).resolve().parent.parent
UMBRAL_COS, UMBRAL_REVISION, UMBRAL_JACCARD, UMBRAL_NUM = 0.90, 0.80, 0.5, 0.75


def _norm(t: str) -> str:
    return " ".join(_palabras(t))


def _palabras(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", t)


def _trigramas(t):
    w = _palabras(t)
    return {tuple(w[i:i + 3]) for i in range(len(w) - 2)}


def _jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def _numeros(t):
    return frozenset(x.replace(",", ".") for x in re.findall(r"\d+(?:[.,]\d+)?", t))


def _cargar(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def _cos(a, b):
    num = sum(x * y for x, y in zip(a, b))
    return num / ((sum(x * x for x in a) ** 0.5) * (sum(y * y for y in b) ** 0.5))


def main():
    train = _cargar(ROOT / "data" / "train.jsonl")
    evals = [dict(e, conjunto="eval_rag") for e in _cargar(ROOT / "data" / "eval_rag.jsonl")] + \
            [dict(e, conjunto="compare10") for e in _cargar(ROOT / "data" / "compare10.jsonl")]
    vt = llm.embed([t["pregunta"] for t in train])
    ve = llm.embed([e["pregunta"] for e in evals])

    fugas, revision, todos = [], [], []
    for e, v_e in zip(evals, ve):
        for t, v_t in zip(train, vt):
            cos = _cos(v_e, v_t)
            jac = _jaccard(_trigramas(e["pregunta"]), _trigramas(t["pregunta"]))
            mismos_num = _numeros(e["pregunta"]) == _numeros(t["pregunta"]) and bool(_numeros(e["pregunta"]))
            motivo = None
            if _norm(e["pregunta"]) == _norm(t["pregunta"]):
                motivo = "literal"
            elif jac >= UMBRAL_JACCARD:
                motivo = f"jaccard={jac:.2f}"
            elif cos >= UMBRAL_COS:
                motivo = f"coseno={cos:.3f}"
            elif mismos_num and cos >= UMBRAL_NUM:
                motivo = f"mismos números y coseno={cos:.3f}"
            fila = (cos, jac, e["conjunto"], e["id"], e["pregunta"], t["id"], t["pregunta"], motivo)
            todos.append(fila)
            if motivo:
                fugas.append(fila)
            elif cos >= UMBRAL_REVISION:
                revision.append(fila)

    todos.sort(reverse=True)
    out = ROOT / "eval" / "results" / "leakage_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("# Reporte de separación entrenamiento / evaluación\n\n")
        f.write(f"- Preguntas de entrenamiento: {len(train)}; de evaluación: {len(evals)} "
                f"(eval_rag + compare10); pares comparados: {len(todos)}\n")
        f.write(f"- Umbrales: coseno ≥ {UMBRAL_COS}, Jaccard de trigramas ≥ {UMBRAL_JACCARD}, "
                f"mismos números con coseno ≥ {UMBRAL_NUM}, revisión manual ≥ {UMBRAL_REVISION}\n")
        f.write(f"- **Fugas detectadas: {len(fugas)}**; pares para revisión manual: {len(revision)}\n\n")
        f.write("## Los 15 pares más similares\n\n| coseno | jaccard | conjunto | eval | pregunta eval | train | pregunta train | fuga |\n|---|---|---|---|---|---|---|---|\n")
        for c, j, cj, eid, ep, tid, tp, m in todos[:15]:
            f.write(f"| {c:.3f} | {j:.2f} | {cj} | {eid} | {ep} | {tid} | {tp} | {m or 'no'} |\n")
        if revision:
            f.write("\n## Pares en revisión manual (0,80 ≤ coseno < 0,90)\n\n")
            for c, j, cj, eid, ep, tid, tp, m in sorted(revision, reverse=True):
                f.write(f"- {c:.3f} · {eid} «{ep}» ↔ {tid} «{tp}»\n")
    print(f"Fugas: {len(fugas)} | revisión manual: {len(revision)} | reporte: {out}")
    for fila in fugas:
        print("  FUGA", fila[3], "<->", fila[5], fila[7])
    sys.exit(1 if fugas else 0)


if __name__ == "__main__":
    main()
