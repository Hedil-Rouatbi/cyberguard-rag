"""Étape 6 — Retrieval : vectorisation de la question et recherche des Top-k chunks."""
from src.config import TOP_K
from src.indexing import embed_texts, get_collection


def retrieve(question: str, k: int = TOP_K) -> list[dict]:
    """Recherche sémantique (similarité cosinus) des k chunks les plus proches.

    Retourne une liste triée : {"text", "source", "page", "chunk_id", "score"},
    où score = similarité cosinus (1 - distance cosinus de Chroma).
    """
    collection = get_collection()
    if collection.count() == 0:
        raise RuntimeError("Index vide : lancez d'abord `python ingest.py`.")
    query_vector = embed_texts([question])[0]
    res = collection.query(query_embeddings=[query_vector], n_results=k,
                           include=["documents", "metadatas", "distances"])
    results = []
    for text, meta, dist in zip(res["documents"][0], res["metadatas"][0],
                                res["distances"][0]):
        results.append({
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "chunk_id": meta["chunk_id"],
            "score": round(1 - dist, 4),
        })
    return results
