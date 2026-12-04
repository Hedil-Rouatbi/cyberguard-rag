"""Construit l'index : Loading -> Preprocessing -> Chunking -> Embeddings -> Indexing.

Usage : python ingest.py
Les affichages servent aussi aux captures d'écran de la fiche-réponse.
"""
from src.chunking import chunk_documents
from src.config import CHUNK_OVERLAP, CHUNK_SIZE, EMBEDDING_MODEL
from src.indexing import embed_and_index
from src.loader import describe_documents, load_documents
from src.preprocessing import preprocess_documents


def line(title: str) -> None:
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def main() -> None:
    # 1. Loading
    line("1. DOCUMENTS CHARGÉS")
    infos = describe_documents()
    if not infos:
        raise SystemExit("Aucun PDF trouvé dans data/.")
    for d in infos:
        print(f"- {d['document']:<45} {d['pages']:>3} pages  {d['taille_ko']:>8} Ko")
    print(f"Total : {len(infos)} documents, {sum(d['pages'] for d in infos)} pages")
    raw_pages = load_documents()

    # 2. Parsing & preprocessing
    line("2. EXTRAIT DE TEXTE AVANT / APRÈS PRÉTRAITEMENT")
    pages = preprocess_documents(raw_pages)
    sample = next((p for p in raw_pages if len(p["text"].strip()) > 300),
                  max(raw_pages, key=lambda p: len(p["text"])))
    cleaned = next((p for p in pages if p["source"] == sample["source"]
                    and p["page"] == sample["page"]), {"text": ""})
    print(f"[{sample['source']} - page {sample['page']}]")
    print("--- Brut ---\n" + sample["text"][:400])
    print("--- Nettoyé ---\n" + cleaned["text"][:400])
    print(f"\nPages conservées : {len(pages)} / {len(raw_pages)} (pages vides écartées)")

    # 3. Chunking
    line("3. CHUNKING")
    chunks = chunk_documents(pages)
    print(f"chunk_size={CHUNK_SIZE} | chunk_overlap={CHUNK_OVERLAP} | unité=caractères")
    print(f"Nombre total de chunks : {len(chunks)}")
    for c in chunks[:2]:
        print(f"\nMétadonnées : {c['metadata']}\nContenu : {c['text'][:300]}...")

    # 4-5. Embeddings + indexing
    line("4-5. EMBEDDINGS ET INDEXATION")
    collection, dim = embed_and_index(chunks)
    print(f"Modèle d'embedding : {EMBEDDING_MODEL}")
    print(f"Dimension des vecteurs : {dim}")
    print(f"Vector store : ChromaDB (persistant, index HNSW, distance cosinus)")
    print(f"Nombre de vecteurs indexés : {collection.count()}")


if __name__ == "__main__":
    main()
