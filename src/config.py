"""Paramètres centraux du projet RAG (modifiables ici ou via le fichier .env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"            # dossier contenant les PDF du corpus
CHROMA_DIR = ROOT_DIR / "chroma_db"     # dossier de persistance du vector store
COLLECTION_NAME = "cybersecurite"

# Chunking (unité : caractères)
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# Embeddings : modèle multilingue (corpus en français), vecteurs de dimension 384
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Retrieval
TOP_K = 4
# Similarité cosinus minimale : en dessous, le chunk est jugé non pertinent
MIN_SIMILARITY = 0.30

# LLM : deux fournisseurs possibles, "groq" (API en ligne) ou "ollama" (local)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
TEMPERATURE = 0.1

# Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Ollama (serveur local, aucune clé nécessaire)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

NO_ANSWER_MESSAGE = (
    "Je ne trouve pas d'information suffisante dans le corpus documentaire "
    "pour répondre à cette question."
)
