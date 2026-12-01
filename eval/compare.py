"""Comparación de dos versiones del agente sobre las 10 preguntas (rúbrica: eval/rubric.md).

Ruta 1 (modelo base vs ajustado):
    python -m eval.compare --nombre ruta1 --a qwen2.5:3b-instruct --b infra-ft
Respaldo Ruta 2 (sin vs con few-shot dinámico, mismo modelo):
    python -m eval.compare --nombre ruta2 --a qwen2.5:3b-instruct --b qwen2.5:3b-instruct --fewshot-b tipo

Garantías:
  - El contexto (fragmentos o resultado de la herramienta) se calcula UNA vez y se guarda en
    eval/results/compare_context.json; ambas versiones reciben exactamente el mismo.
  - El mismo SYSTEM_PROMPT (app.prompts) y el mismo tipo por pregunta.
  - Se puntúa la salida CRUDA de redactar(), sin el postproceso de citas de producción.
"""
import argparse
import json
import random
import re
import statistics
import time
from pathlib import Path

from app import agent, rag
from app.tools import sla

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "eval" / "results"
CTX = RES / "compare_context.json"


# ----------------------------------------------------------------------------- contexto fijo
def contexto(preguntas):
    if CTX.exists():
        return json.loads(CTX.read_text(encoding="utf-8"))
    ctx = {}
    for p in preguntas:
        if p["tipo"] == "conceptual":
            ctx[p["id"]] = {"fragmentos": [{"texto": f.texto, "cita": f.cita} for f in rag.retrieve(p["pregunta"])]}
        elif p["tipo"] == "calculo":
            ctx[p["id"]] = {"resultado": sla.ejecutar(p["pregunta"])}
        else:
            ctx[p["id"]] = {}
    RES.mkdir(parents=True, exist_ok=True)
    CTX.write_text(json.dumps(ctx, ensure_ascii=False, indent=1), encoding="utf-8")
    return ctx


# ----------------------------------------------------------------------------- rúbrica automática
BULLET = re.compile(r"^\s*([-•*]|\d+[.)])\s+")


def score_formato(txt: str, tipo: str) -> int:
    lineas = [l for l in txt.strip().splitlines() if l.strip()]
    if not lineas:
        return 0
    n_bullets = sum(1 for l in lineas if BULLET.match(l))
    if tipo == "directa":
        if len(lineas) <= 3 and n_bullets == 0 and "fuentes:" not in txt.lower():
            return 2
        return 1 if len(lineas) <= 5 else 0
    negrita = bool(re.match(r"^\s*\*\*[^*]+\*\*", lineas[0]))
    vinetas = 2 <= n_bullets <= 4
    return int(negrita) + int(vinetas)


def score_citas(txt: str, fragmentos) -> int:
    k = len(fragmentos)
    marcas = [int(n) for n in re.findall(r"\[(\d+)\]", txt)]
    if any(not 1 <= m <= k for m in marcas):
        return 0  # cita inventada
    linea = next((l for l in txt.splitlines() if l.lower().strip().startswith("fuentes")), "")
    docs = {f["cita"].split(",")[0] for f in fragmentos}
    fuentes_ok = bool(linea) and any(d in linea for d in docs)
    return int(bool(marcas)) + int(fuentes_ok)


def _valores_clave(r: dict) -> list[str]:
    res = r["resultado"]
    if r["operacion"] == "downtime_permitido":
        return list(res["downtime_permitido"].values())
    return [res.get("disponibilidad_total") or res.get("disponibilidad")]


def _norm_num(t: str) -> str:
    return re.sub(r"(\d),(\d)", r"\1.\2", t).replace(" ", " ")


def score_herramienta(txt: str, resultado: dict) -> int:
    t = _norm_num(txt)
    valores = all(v.replace(" %", "") in t for v in _valores_clave(resultado))
    nombra = "calculadora" in t.lower() or resultado["operacion"] in t
    return int(valores) + int(nombra)


# ----------------------------------------------------------------------------- ejecución
def correr(preguntas, ctx, modelo, fewshot):
    out = []
    for p in preguntas:
        c = ctx[p["id"]]
        t0 = time.perf_counter()
        txt, ejemplos = agent.redactar(p["tipo"], p["pregunta"], c.get("fragmentos"), c.get("resultado"),
                                       model=modelo, fewshot_mode=fewshot)
        lat = time.perf_counter() - t0
        s = {"F": score_formato(txt, p["tipo"])}
        if p["tipo"] == "conceptual":
            s["C"] = score_citas(txt, c["fragmentos"])
        if p["tipo"] == "calculo":
            s["H"] = score_herramienta(txt, c["resultado"])
        out.append({"id": p["id"], "tipo": p["tipo"], "respuesta": txt, "latencia_s": round(lat, 2),
                    "scores": s, "fewshot_ids": ejemplos})
        print(f"  {p['id']} {p['tipo']:<10} {lat:6.1f}s {s}")
    return out


def resumen(res):
    pts = sum(sum(r["scores"].values()) for r in res)
    maxi = sum(2 * len(r["scores"]) for r in res)
    lat = [r["latencia_s"] for r in res]
    return {"puntos": pts, "maximo": maxi, "pct": round(100 * pts / maxi, 1),
            "latencia_prom_s": round(statistics.mean(lat), 2), "latencia_max_s": max(lat)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nombre", required=True)
    ap.add_argument("--a", required=True, help="modelo versión A")
    ap.add_argument("--b", required=True, help="modelo versión B")
    ap.add_argument("--fewshot-a", default="off")
    ap.add_argument("--fewshot-b", default="off")
    ap.add_argument("--warmup", action="store_true", help="una llamada previa para no medir la carga del modelo")
    args = ap.parse_args()

    preguntas = [json.loads(l) for l in open(ROOT / "data" / "compare10.jsonl", encoding="utf-8") if l.strip()]
    ctx = contexto(preguntas)
    versiones = {"A": (args.a, args.fewshot_a), "B": (args.b, args.fewshot_b)}
    resultados = {}
    for v, (modelo, fs) in versiones.items():
        if args.warmup:
            agent.redactar("directa", "hola", model=modelo, fewshot_mode="off")
        print(f"Versión {v}: modelo={modelo} fewshot={fs}")
        resultados[v] = correr(preguntas, ctx, modelo, fs)

    data = {"nombre": args.nombre, "versiones": {v: {"modelo": m, "fewshot": f} for v, (m, f) in versiones.items()},
            "resumen": {v: resumen(r) for v, r in resultados.items()}, "resultados": resultados}
    (RES / f"compare_{args.nombre}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    # tabla + anexo ciego para puntuar G a mano
    rnd = random.Random(42)
    with open(RES / f"compare_{args.nombre}.md", "w", encoding="utf-8") as f:
        f.write(f"# Comparación «{args.nombre}»\n\n")
        for v, (m, fs) in versiones.items():
            f.write(f"- **{v}**: `{m}` · few-shot: `{fs}`\n")
        f.write("\nCriterios (ver `eval/rubric.md`): F formato, C citación, H herramienta (0–2 c/u, automáticos); "
                "G anclaje (manual, ver anexo).\n\n")
        f.write("| id | tipo | F A | F B | C A | C B | H A | H B | lat A (s) | lat B (s) |\n|---|---|---|---|---|---|---|---|---|---|\n")
        for ra, rb in zip(resultados["A"], resultados["B"]):
            g = lambda r, k: r["scores"].get(k, "–")  # noqa: E731
            f.write(f"| {ra['id']} | {ra['tipo']} | {g(ra, 'F')} | {g(rb, 'F')} | {g(ra, 'C')} | {g(rb, 'C')} | "
                    f"{g(ra, 'H')} | {g(rb, 'H')} | {ra['latencia_s']} | {rb['latencia_s']} |\n")
        for v in versiones:
            s = data["resumen"][v]
            f.write(f"\n**{v}: {s['puntos']}/{s['maximo']} ({s['pct']} %)** · latencia promedio {s['latencia_prom_s']} s "
                    f"(máx. {s['latencia_max_s']} s)")
        f.write("\n\n## Anexo ciego para puntuar G (anclaje)\n\nEl orden X/Y es aleatorio (semilla 42); "
                "la clave está al final.\n")
        clave = []
        for ra, rb in zip(resultados["A"], resultados["B"]):
            par = [("A", ra), ("B", rb)]
            rnd.shuffle(par)
            clave.append(f"{ra['id']}: X={par[0][0]}, Y={par[1][0]}")
            p = next(q for q in preguntas if q["id"] == ra["id"])
            f.write(f"\n### {ra['id']} — {p['pregunta']}\n\n**X:**\n\n{par[0][1]['respuesta']}\n\n**Y:**\n\n{par[1][1]['respuesta']}\n\nG(X)=__  G(Y)=__\n")
        f.write("\n<details><summary>Clave</summary>\n\n" + "\n".join(f"- {c}" for c in clave) + "\n</details>\n")
    for v in versiones:
        print(v, data["resumen"][v])


if __name__ == "__main__":
    main()
