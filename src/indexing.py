"""Étapes 4 et 5 — Embeddings, Indexing & Storage (Sentence Transformers + ChromaDB)."""
from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer

from src.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL

from src.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Charge (une seule fois) le modèle d'embedding."""
    return SentenceTransformer(EMBEDDING_MODEL)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Étape 4 — calcule les embeddings normalisés d'une liste de textes."""
    model = get_embedding_model()
    vectors = model.encode(texts, normalize_embeddings=True,
                           show_progress_bar=len(texts) > 32)
    return vectors.tolist()


def get_collection(reset: bool = False):
    """Ouvre la collection Chroma persistante (distance cosinus, index HNSW)."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    return client.get_or_create_collection(
        name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )


def embed_and_index(chunks: list[dict], batch_size: int = 128):
    """Étape 5 — calcule les embeddings des chunks et les stocke dans Chroma.

    Retourne la collection ainsi que la dimension des vecteurs.
    """
    collection = get_collection(reset=True)
    dimension = None
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]
        vectors = embed_texts([c["text"] for c in batch])
        dimension = len(vectors[0])
        collection.add(
            ids=[c["metadata"]["chunk_id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
            embeddings=vectors,
        )
    return collection, dimension


"""Étapes 4 et 5 — Embeddings, Indexing & Storage (Sentence Transformers + ChromaDB)."""
from functools import lru_cache

# Sur certains serveurs Linux (ex. Streamlit Cloud), le sqlite3 système est trop
# ancien pour ChromaDB : on utilise alors pysqlite3 s'il est installé.
try:
    import sys
    import pysqlite3  # noqa: F401
    sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
except ImportError:
    pass




@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Charge (une seule fois) le modèle d'embedding."""
    return SentenceTransformer(EMBEDDING_MODEL)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Étape 4 — calcule les embeddings normalisés d'une liste de textes."""
    model = get_embedding_model()
    vectors = model.encode(texts, normalize_embeddings=True,
                           show_progress_bar=len(texts) > 32)
    return vectors.tolist()


def get_collection(reset: bool = False):
    """Ouvre la collection Chroma persistante (distance cosinus, index HNSW)."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    return client.get_or_create_collection(
        name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )


def build_index() -> int:
    """Enchaîne les étapes 1 à 5 sans affichage et retourne le nombre de vecteurs.

    Utilisé par l'application quand l'index est absent (premier lancement,
    déploiement en ligne où le dossier chroma_db/ n'est pas versionné).
    """
    from src.chunking import chunk_documents
    from src.loader import load_documents
    from src.preprocessing import preprocess_documents

    chunks = chunk_documents(preprocess_documents(load_documents()))
    collection, _ = embed_and_index(chunks)
    return collection.count()


def embed_and_index(chunks: list[dict], batch_size: int = 128):
    """Étape 5 — calcule les embeddings des chunks et les stocke dans Chroma.

    Retourne la collection ainsi que la dimension des vecteurs.
    """
    collection = get_collection(reset=True)
    dimension = None
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]
        vectors = embed_texts([c["text"] for c in batch])
        dimension = len(vectors[0])
        collection.add(
            ids=[c["metadata"]["chunk_id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
            embeddings=vectors,
        )
    return collection, dimension
