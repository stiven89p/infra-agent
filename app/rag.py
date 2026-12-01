"""Recuperación: pregunta -> embedding -> k fragmentos más cercanos en Chroma."""
from dataclasses import dataclass

import chromadb
from chromadb.config import Settings

from app import config, llm

COLECCION = "corpus"


@dataclass
class Fragmento:
    texto: str
    cita: str      # "doc, pág. N" o "doc, secc. «...»"
    doc: str
    pagina: int
    seccion: str
    score: float   # similitud coseno (1 = idéntico)


def _client():
    return chromadb.PersistentClient(path=config.CHROMA_DIR, settings=Settings(anonymized_telemetry=False))


def reset_collection():
    c = _client()
    try:
        c.delete_collection(COLECCION)
    except Exception:
        pass
    return c.create_collection(COLECCION, metadata={"hnsw:space": "cosine"})


_col = None


def _collection():
    global _col
    if _col is None:
        _col = _client().get_collection(COLECCION)
    return _col


def retrieve(pregunta: str, k: int | None = None) -> list[Fragmento]:
    k = k or config.RAG_K
    q = llm.embed([pregunta])[0]
    res = _collection().query(query_embeddings=[q], n_results=k)
    out = []
    for texto, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        out.append(Fragmento(texto=texto, cita=meta["cita"], doc=meta["doc"],
                             pagina=int(meta.get("pagina", 0)), seccion=meta.get("seccion", ""),
                             score=round(1 - dist, 4)))
    return out
