"""Étape 1 — Loading : chargement des fichiers PDF du corpus."""
from pathlib import Path

import pymupdf  # PyMuPDF

from src.config import DATA_DIR


def list_documents(data_dir: Path = DATA_DIR) -> list[Path]:
    """Retourne la liste triée des fichiers PDF présents dans le dossier data/."""
    return sorted(Path(data_dir).glob("*.pdf"))


def load_documents(data_dir: Path = DATA_DIR) -> list[dict]:
    """Charge chaque PDF page par page avec PyMuPDF.

    Retourne une liste de pages : {"text", "source", "page"}.
    La page est numérotée à partir de 1 pour l'affichage des sources.
    """
    pages = []
    for pdf_path in list_documents(data_dir):
        with pymupdf.open(pdf_path) as doc:
            for page_index, page in enumerate(doc):
                pages.append({
                    "text": page.get_text("text"),
                    "source": pdf_path.name,
                    "page": page_index + 1,
                })
    return pages


def describe_documents(data_dir: Path = DATA_DIR) -> list[dict]:
    """Résumé des documents chargés (nom, nombre de pages, taille en Ko)."""
    infos = []
    for pdf_path in list_documents(data_dir):
        with pymupdf.open(pdf_path) as doc:
            infos.append({
                "document": pdf_path.name,
                "pages": doc.page_count,
                "taille_ko": round(pdf_path.stat().st_size / 1024, 1),
            })
    return infos
