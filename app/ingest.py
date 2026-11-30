"""Ingesta del corpus: documentos -> fragmentos con metadatos -> embeddings -> Chroma.

Uso:  python -m app.ingest          (reconstruye la colección desde cero)

Cada fragmento conserva:
  doc      identificador del documento (nombre del archivo sin extensión)
  pagina   página física del PDF (1..N)        -- solo PDF
  seccion  encabezado de sección (RFC / .md)   -- solo texto
  cita     etiqueta lista para citar, p. ej. "nist-sp-800-145, pág. 2"
"""
import re
import sys
from pathlib import Path

from pypdf import PdfReader

from app import config, llm, rag

CHUNK = 800      # caracteres por fragmento
OVERLAP = 150    # solapamiento entre fragmentos consecutivos
MIN_LEN = 120    # descarta fragmentos casi vacíos (pies de página, índices)

RFC_SECTION = re.compile(r"^(\d+(?:\.\d+)*)\.?\s{1,3}([A-Z][^\n]{2,70})$", re.M)
MD_SECTION = re.compile(r"^##\s+(.+)$", re.M)


def _limpiar(t: str) -> str:
    t = t.replace("\f", "\n")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\.{5,}", " ", t)            # puntos de relleno de los índices
    t = re.sub(r"\n\s*\n+", "\n\n", t)
    return t.strip()


def _trocear(texto: str) -> list[str]:
    """Ventana deslizante que intenta cortar en un fin de párrafo u oración."""
    texto = _limpiar(texto)
    out, i = [], 0
    while i < len(texto):
        fin = min(i + CHUNK, len(texto))
        if fin < len(texto):
            corte = max(texto.rfind("\n\n", i + CHUNK // 2, fin), texto.rfind(". ", i + CHUNK // 2, fin))
            if corte > 0:
                fin = corte + 1
        pedazo = texto[i:fin].strip()
        if len(pedazo) >= MIN_LEN:
            out.append(pedazo)
        if fin >= len(texto):
            break
        i = max(fin - OVERLAP, i + 1)
    return out


def _pdf(path: Path):
    doc = path.stem
    for n, page in enumerate(PdfReader(path).pages, start=1):
        for ch in _trocear(page.extract_text() or ""):
            yield ch, {"doc": doc, "pagina": n, "seccion": "", "cita": f"{doc}, pág. {n}"}


def _texto(path: Path):
    doc = path.stem
    raw = path.read_text(encoding="utf-8", errors="ignore")
    patron = MD_SECTION if path.suffix == ".md" else RFC_SECTION
    marcas = list(patron.finditer(raw))
    bloques = []
    if not marcas or marcas[0].start() > 0:
        bloques.append(("Encabezado", raw[: marcas[0].start() if marcas else len(raw)]))
    for k, m in enumerate(marcas):
        fin = marcas[k + 1].start() if k + 1 < len(marcas) else len(raw)
        titulo = " ".join(g for g in m.groups() if g).strip()
        bloques.append((titulo, raw[m.start():fin]))
    for titulo, cuerpo in bloques:
        for ch in _trocear(cuerpo):
            yield ch, {"doc": doc, "pagina": 0, "seccion": titulo, "cita": f"{doc}, secc. «{titulo}»"}


def cargar_fragmentos(corpus_dir: Path = config.CORPUS_DIR) -> list[tuple[str, dict]]:
    frags = []
    for path in sorted(corpus_dir.iterdir()):
        if path.name == "SOURCES.md":
            continue
        if path.suffix == ".pdf":
            frags.extend(_pdf(path))
        elif path.suffix in (".txt", ".md"):
            frags.extend(_texto(path))
    return frags


def main():
    frags = cargar_fragmentos()
    print(f"{len(frags)} fragmentos de {len({m['doc'] for _, m in frags})} documentos")
    col = rag.reset_collection()
    lote = 32
    for i in range(0, len(frags), lote):
        parte = frags[i:i + lote]
        textos = [t for t, _ in parte]
        col.add(
            ids=[f"f{i + j:05d}" for j in range(len(parte))],
            documents=textos,
            metadatas=[m for _, m in parte],
            embeddings=llm.embed(textos),
        )
        print(f"  {min(i + lote, len(frags))}/{len(frags)}", end="\r", file=sys.stderr)
    print(f"\nColección lista en {config.CHROMA_DIR}")


if __name__ == "__main__":
    main()
