"""Interface Streamlit de l'assistant documentaire RAG en cybersécurité.

Usage : streamlit run app.py
"""
import streamlit as st

from src.config import EMBEDDING_MODEL, LLM_PROVIDER, MIN_SIMILARITY, TOP_K
from src.generator import generate_answer, model_name
from src.indexing import get_collection
from src.loader import describe_documents
from src.retriever import retrieve

st.set_page_config(page_title="Assistant Cybersécurité RAG", page_icon="🛡️", layout="wide")

# ---------- Barre latérale ----------
with st.sidebar:
    st.header("⚙️ Paramètres")
    providers = {"Groq (API en ligne)": "groq", "Ollama (local)": "ollama"}
    labels = list(providers)
    default = 1 if LLM_PROVIDER == "ollama" else 0
    provider = providers[st.radio("Fournisseur LLM", labels, index=default)]
    top_k = st.slider("Nombre de chunks récupérés (Top-k)", 1, 10, TOP_K)
    diagnostic = st.toggle("Mode diagnostic (afficher les chunks)", value=False)
    if st.button("🗑️ Effacer l'historique"):
        st.session_state.history = []

    st.divider()
    st.subheader("📚 Corpus indexé")
    for d in describe_documents():
        st.caption(f"• {d['document']} — {d['pages']} p.")
    try:
        st.caption(f"Vecteurs indexés : **{get_collection().count()}**")
    except Exception:
        st.warning("Index introuvable : lancez `python ingest.py`.")
    st.caption(f"Embeddings : `{EMBEDDING_MODEL.split('/')[-1]}`")
    st.caption(f"LLM : `{model_name(provider)}` ({provider})")
    st.caption(f"Seuil de similarité : {MIN_SIMILARITY}")

# ---------- Zone principale ----------
st.title("🛡️ Assistant documentaire — Cybersécurité")
st.write("Posez une question sur les bonnes pratiques de cybersécurité. "
         "Les réponses s'appuient uniquement sur les guides officiels du corpus.")

if "history" not in st.session_state:
    st.session_state.history = []


def show_turn(turn: dict, show_chunks: bool) -> None:
    """Affiche un échange : réponse, sources et (optionnellement) les chunks."""
    with st.chat_message("user"):
        st.write(turn["question"])
    with st.chat_message("assistant"):
        st.write(turn["answer"])
        if turn["sources"]:
            st.markdown("**Sources :**")
            for s in turn["sources"]:
                st.markdown(f"- [{s['n']}] `{s['source']}` — page {s['page']} "
                            f"(similarité {s['score']:.2f})")
        else:
            st.caption("Aucune source utilisée.")
        if turn.get("llm"):
            st.caption(f"Modèle : {turn['llm']}")
        if show_chunks:
            with st.expander(f"🔎 Diagnostic : Top-{len(turn['chunks'])} chunks récupérés"):
                for i, c in enumerate(turn["chunks"], start=1):
                    ok = "✅" if c["score"] >= MIN_SIMILARITY else "❌ sous le seuil"
                    st.markdown(f"**#{i} — {c['source']}, page {c['page']} — "
                                f"score {c['score']:.3f}** {ok}  \n`{c['chunk_id']}`")
                    st.text(c["text"])
                if turn.get("prompt"):
                    st.markdown("**Prompt envoyé au LLM :**")
                    st.code(turn["prompt"], language="text")


# Historique de la session
for turn in st.session_state.history:
    show_turn(turn, diagnostic)

question = st.chat_input("Votre question…")
if question:
    with st.spinner("Recherche dans le corpus et génération de la réponse…"):
        try:
            chunks = retrieve(question, k=top_k)
            result = generate_answer(question, chunks, provider=provider)
            turn = {"question": question, "chunks": chunks, **result}
            st.session_state.history.append(turn)
            show_turn(turn, diagnostic)
        except Exception as e:
            st.error(f"Erreur : {e}")
