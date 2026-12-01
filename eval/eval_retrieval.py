"""Evaluación de la recuperación: ¿aparece el fragmento correcto entre los k primeros?

    python -m eval.eval_retrieval            (k declarado = RAG_K = 4)

Un fragmento recuperado es CORRECTO si pertenece al documento fuente esperado y
su página está en la lista de páginas esperadas (PDF) o su sección está en la
lista de secciones esperadas (RFC / SRE Book). Se reporta también hit@1, hit@8 y MRR@8.
"""
import json
from pathlib import Path

from app import config, rag

ROOT = Path(__file__).resolve().parent.parent
K_MAX = 8


def correcto(frag, fuente) -> bool:
    if frag.doc != fuente["doc"]:
        return False
    if "paginas" in fuente:
        return frag.pagina in fuente["paginas"]
    return frag.seccion in fuente["secciones"]


def main():
    k = config.RAG_K
    preguntas = [json.loads(l) for l in open(ROOT / "data" / "eval_rag.jsonl", encoding="utf-8") if l.strip()]
    filas, hits = [], {1: 0, k: 0, K_MAX: 0}
    mrr = 0.0
    for p in preguntas:
        frs = rag.retrieve(p["pregunta"], k=K_MAX)
        rango = next((i + 1 for i, f in enumerate(frs) if correcto(f, p["fuente"])), None)
        for kk in hits:
            hits[kk] += int(rango is not None and rango <= kk)
        mrr += 1 / rango if rango else 0
        filas.append((p, rango, frs[:k]))

    n = len(preguntas)
    out = ROOT / "eval" / "results" / "retrieval.md"
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Evaluación de recuperación (k = {k})\n\n")
        f.write(f"Embeddings: `{config.MODEL_EMBED}` · Base vectorial: Chroma (coseno) · "
                f"Fragmentos de ~800 caracteres con solapamiento de 150\n\n")
        f.write("| Métrica | Valor |\n|---|---|\n")
        f.write(f"| Preguntas | {n} |\n")
        f.write(f"| **Fragmento correcto en el top-{k}** | **{hits[k]} / {n} ({hits[k] / n:.0%})** |\n")
        f.write(f"| hit@1 | {hits[1]} / {n} |\n| hit@{K_MAX} | {hits[K_MAX]} / {n} |\n| MRR@{K_MAX} | {mrr / n:.3f} |\n\n")
        f.write(f"| id | pregunta | fuente esperada | rango del correcto | top-{k} recuperado |\n|---|---|---|---|---|\n")
        for p, rango, top in filas:
            fu = p["fuente"]
            esperado = fu["doc"] + (" p." + ",".join(map(str, fu["paginas"])) if "paginas" in fu
                                    else " §" + " / ".join(fu["secciones"]))
            marca = f"{rango}" if rango and rango <= k else (f"{rango} (fuera de top-{k})" if rango else "no aparece")
            tops = "<br>".join(f"{f.cita} ({f.score:.2f})" for f in top)
            f.write(f"| {p['id']} | {p['pregunta']} | {esperado} | {marca} | {tops} |\n")
    print(f"hit@{k} = {hits[k]}/{n} | hit@1 = {hits[1]}/{n} | MRR@{K_MAX} = {mrr / n:.3f} -> {out}")


if __name__ == "__main__":
    main()
