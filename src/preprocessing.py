"""Étape 2 — Parsing & Preprocessing : nettoyage du texte extrait."""
import re
import unicodedata

# Ligatures et caractères typographiques fréquents dans les PDF
_REPLACEMENTS = {
    "ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl",
    "’": "'", "‘": "'", " ": " ", " ": " ",
    "•": "-", "●": "-", "■": "-", "": "-",
}


def clean_text(text: str) -> str:
    """Nettoie le texte d'une page.

    - normalisation Unicode (NFC) et remplacement des ligatures ;
    - suppression des caractères de contrôle ;
    - recollage des mots coupés en fin de ligne (« sécu-\\nrité » -> « sécurité ») ;
    - fusion des retours à la ligne internes aux paragraphes ;
    - réduction des espaces multiples.
    """
    text = unicodedata.normalize("NFC", text)
    for old, new in _REPLACEMENTS.items():
        text = text.replace(old, new)
    text = "".join(c for c in text if c in "\n\t" or unicodedata.category(c)[0] != "C")
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)          # césures
    text = re.sub(r"\n{2,}", "<PARA>", text)                 # garde les paragraphes
    text = re.sub(r"\s*\n\s*", " ", text)                    # lignes -> espace
    text = text.replace("<PARA>", "\n\n")
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def preprocess_documents(pages: list[dict], min_chars: int = 30) -> list[dict]:
    """Applique clean_text à chaque page et écarte les pages quasi vides
    (couvertures, pages blanches) contenant moins de `min_chars` caractères."""
    cleaned = []
    for page in pages:
        text = clean_text(page["text"])
        if len(text) >= min_chars:
            cleaned.append({**page, "text": text})
    return cleaned
