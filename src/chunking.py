"""Étape 3 — Chunking & Metadata : découpage en chunks avec métadonnées."""
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_OVERLAP, CHUNK_SIZE


def chunk_documents(pages: list[dict],
                    chunk_size: int = CHUNK_SIZE,
                    chunk_overlap: int = CHUNK_OVERLAP) -> list[dict]:
    """Découpe chaque page en chunks avec RecursiveCharacterTextSplitter.

    Le découpage se fait page par page pour conserver le numéro de page.
    Métadonnées : source (nom du PDF), page, chunk_id (identifiant unique).
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )
    chunks = []
    for page in pages:
        for i, piece in enumerate(splitter.split_text(page["text"])):
            chunks.append({
                "text": piece,
                "metadata": {
                    "source": page["source"],
                    "page": page["page"],
                    "chunk_id": f"{page['source']}_p{page['page']}_c{i}",
                },
            })
    return chunks
