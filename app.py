"""CyberGuard RAG — interface Streamlit de l'assistant documentaire en cybersécurité.

Usage : streamlit run app.py
Les étapes 6 à 8 du pipeline sont appelées ici : retrieve() puis generate_answer().
"""
import html

import streamlit as st

from src.config import EMBEDDING_MODEL, LLM_PROVIDER, MIN_SIMILARITY, TOP_K
from src.generator import generate_answer, model_name
from src.indexing import build_index, get_collection
from src.loader import describe_documents
from src.retriever import retrieve

st.set_page_config(page_title="CyberGuard RAG", page_icon="🛡️", layout="wide",
                   initial_sidebar_state="auto")

SHIELD = """<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" aria-hidden="true">
<path d="M12 2.5 4 5.6v6.1c0 4.9 3.4 8.6 8 9.8 4.6-1.2 8-4.9 8-9.8V5.6L12 2.5Z"
 stroke="#4CC9F0" stroke-width="1.6" stroke-linejoin="round"/>
<path d="m8.6 12.1 2.4 2.4 4.6-4.9" stroke="#57CC99" stroke-width="1.8"
 stroke-linecap="round" stroke-linejoin="round"/></svg>"""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

:root {
  --nuit: #0D1B2A; --panneau: #13263A; --acier: #24405C;
  --texte: #E6EDF5; --discret: #8FA6BF;
  --signal: #4CC9F0; --vigilance: #F4A259; --valide: #57CC99;
}
html, body, .stApp, .stMarkdown, button, input, textarea, label, p, li {
  font-family: 'IBM Plex Sans', system-ui, sans-serif;
}
[data-testid="stIconMaterial"], .material-symbols-rounded { font-family: 'Material Symbols Rounded' !important; }
.block-container { max-width: 980px; padding-top: 2.2rem; padding-bottom: 7rem; }
header[data-testid="stHeader"] { background: transparent; }

/* ---------- Barre latérale ---------- */
section[data-testid="stSidebar"] { background: var(--panneau); border-right: 1px solid var(--acier); }
section[data-testid="stSidebar"] .block-container { padding-top: 1.4rem; }
.cg-brand { display: flex; align-items: center; gap: .6rem; margin-bottom: 1.4rem; }
.cg-brand b { font-size: 1.15rem; letter-spacing: .01em; color: var(--texte); }
.cg-brand span { display: block; font-size: .78rem; color: var(--discret); }
.cg-side-title { font-size: .82rem; font-weight: 600; color: var(--discret); margin: 1.1rem 0 .4rem; }
.cg-doc { display: flex; justify-content: space-between; gap: .5rem; font-size: .8rem;
  padding: .32rem 0; border-bottom: 1px solid rgba(36,64,92,.6); color: var(--texte); }
.cg-doc em { font-style: normal; color: var(--discret); white-space: nowrap; }
.cg-kv { font-size: .78rem; color: var(--discret); line-height: 1.7; }
.cg-kv code { font-family: 'IBM Plex Mono', monospace; font-size: .74rem; color: var(--texte);
  background: transparent; padding: 0; }

/* ---------- En-tête ---------- */
.cg-hero h1 { font-size: 2.35rem; font-weight: 700; letter-spacing: -.02em; margin: 0;
  color: var(--texte); line-height: 1.1; }
.cg-hero p { color: var(--discret); font-size: 1rem; max-width: 62ch; margin: .6rem 0 0; line-height: 1.55; }
.cg-status { display: flex; flex-wrap: wrap; gap: 1.6rem; margin: 1.3rem 0 1.8rem;
  padding: .75rem 1rem; border: 1px solid var(--acier); border-radius: 10px; font-size: .86rem; }
.cg-status div { color: var(--discret); }
.cg-status strong { color: var(--texte); font-weight: 600; }
.cg-dot { display: inline-block; width: .55rem; height: .55rem; border-radius: 50%;
  background: var(--valide); margin-right: .45rem; box-shadow: 0 0 0 3px rgba(87,204,153,.18); }

/* ---------- Écran d'accueil ---------- */
.cg-empty h3 { font-size: 1.05rem; font-weight: 600; margin: .4rem 0 .2rem; }
.cg-empty p { color: var(--discret); font-size: .9rem; margin: 0 0 .8rem; }
div[class*="st-key-ex-"] button { width: 100%; text-align: left; justify-content: flex-start;
  background: var(--panneau); border: 1px solid var(--acier); border-radius: 10px;
  padding: .85rem 1rem; min-height: 4.4rem; color: var(--texte); }
div[class*="st-key-ex-"] button > div { justify-content: flex-start; width: 100%; }
div[class*="st-key-ex-"] button:hover { border-color: var(--signal); color: var(--texte); }
div[class*="st-key-ex-"] button p, div[class*="st-key-ex-"] button div {
  font-size: .9rem; line-height: 1.45; white-space: normal; overflow: visible; text-overflow: clip; text-align: left; }

/* ---------- Échanges ---------- */
.cg-question { margin: 2rem 0 .7rem; font-size: 1.12rem; font-weight: 600; color: var(--texte);
  padding-left: .9rem; border-left: 3px solid var(--acier); line-height: 1.45; }
div[class*="st-key-answer-"] { background: var(--panneau); border: 1px solid var(--acier);
  border-left: 3px solid var(--signal); border-radius: 12px; padding: 1.1rem 1.3rem 1.4rem; }
div[class*="st-key-refusal-"] { background: rgba(244,162,89,.07); border: 1px solid rgba(244,162,89,.45);
  border-left: 3px solid var(--vigilance); border-radius: 12px; padding: 1.1rem 1.3rem; }
div[class*="st-key-answer-"] .stMarkdown p, div[class*="st-key-answer-"] li { line-height: 1.6; font-size: .97rem; }
.cg-meta { display: flex; justify-content: space-between; align-items: center; font-size: .78rem;
  color: var(--discret); margin-bottom: .3rem; }
.cg-tag { border: 1px solid var(--acier); border-radius: 999px; padding: .1rem .6rem; font-size: .74rem; }
.cg-refusal-title { color: var(--vigilance); font-weight: 600; margin-bottom: .3rem; }
.cg-refusal p { color: var(--texte); margin: 0 0 .4rem; }
.cg-refusal small { color: var(--discret); }

/* ---------- Chaîne de preuves ---------- */
.cg-evidence { margin-top: .9rem; padding-top: .8rem; border-top: 1px dashed var(--acier); }
.cg-evidence-title { font-size: .82rem; font-weight: 600; color: var(--discret); margin-bottom: .45rem; }
.cg-src { display: grid; grid-template-columns: 2rem 1fr 4.5rem 7.5rem 2.8rem; align-items: center;
  gap: .6rem; font-size: .84rem; padding: .3rem 0; }
.cg-src .n { color: var(--signal); font-weight: 600; }
.cg-src .doc { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cg-src .page, .cg-src .score { color: var(--discret); font-variant-numeric: tabular-nums; }
.cg-bar { height: 5px; background: var(--acier); border-radius: 3px; overflow: hidden; }
.cg-bar i { display: block; height: 100%; background: var(--signal); border-radius: 3px; }
.cg-bar.low i { background: var(--vigilance); }

/* ---------- Diagnostic ---------- */
.cg-chunk { border: 1px solid var(--acier); border-radius: 10px; padding: .8rem 1rem; margin-bottom: .7rem; }
.cg-chunk-head { display: flex; justify-content: space-between; gap: 1rem; font-size: .85rem; margin-bottom: .35rem; }
.cg-chunk-head b { font-weight: 600; }
.cg-ok { color: var(--valide); } .cg-low { color: var(--vigilance); }
.cg-id { font-family: 'IBM Plex Mono', monospace; font-size: .72rem; color: var(--discret); margin-bottom: .45rem; }
.cg-chunk-text { font-size: .84rem; line-height: 1.55; color: #C9D6E3; white-space: pre-wrap; }

/* ---------- Saisie ---------- */
div[data-testid="stChatInput"] textarea { font-size: .98rem; }
div[data-testid="stChatInput"] > div { border: 1px solid var(--acier); border-radius: 12px; }
div[data-testid="stChatInput"] > div:focus-within { border-color: var(--signal); }
.cg-foot { margin-top: 2.5rem; font-size: .76rem; color: var(--discret); }

@media (max-width: 640px) {
  .cg-hero h1 { font-size: 1.8rem; }
  .cg-src { grid-template-columns: 1.6rem 1fr 3.8rem 2.6rem; }
  .cg-src .cg-bar { display: none; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

EXAMPLES = [
    "Que faire si l'on a reçu un message d'hameçonnage sans y avoir répondu ?",
    "Quelles mesures permettent de se protéger contre les rançongiciels ?",
    "Comment créer un mot de passe robuste ?",
    "Pourquoi faut-il faire les mises à jour de ses appareils ?",
]


@st.cache_resource(show_spinner=False)
def ensure_index() -> int:
    """Construit l'index automatiquement s'il est vide (ex. déploiement en ligne)."""
    count = get_collection().count()
    if count == 0:
        with st.spinner("Première utilisation : indexation du corpus en cours (1 à 2 minutes)…"):
            count = build_index()
    return count


index_size = ensure_index()
docs = describe_documents()
total_pages = sum(d["pages"] for d in docs)
esc = html.escape

if "history" not in st.session_state:
    st.session_state.history = []

# ---------- Barre latérale : réglages et état du corpus ----------
with st.sidebar:
    st.markdown(f'<div class="cg-brand">{SHIELD.format(s=34)}<div><b>CyberGuard</b>'
                f'<span>Assistant documentaire RAG</span></div></div>', unsafe_allow_html=True)

    providers = {"Groq (en ligne)": "groq", "Ollama (local)": "ollama"}
    labels = list(providers)
    provider = providers[st.radio("Moteur de réponse (LLM)", labels,
                                  index=1 if LLM_PROVIDER == "ollama" else 0)]
    top_k = st.slider("Passages récupérés (Top-k)", 1, 10, TOP_K)
    diagnostic = st.toggle("Mode diagnostic", value=False,
                           help="Affiche les passages récupérés, leurs scores et le prompt envoyé au LLM.")
    if st.button("Effacer l'historique", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    st.markdown('<div class="cg-side-title">Corpus indexé</div>' + "".join(
        f'<div class="cg-doc"><span>{esc(d["document"])}</span><em>{d["pages"]} p.</em></div>'
        for d in docs), unsafe_allow_html=True)
    st.markdown(
        f'<div class="cg-side-title">Configuration</div><div class="cg-kv">'
        f'Vecteurs indexés : <code>{index_size}</code><br>'
        f'Embeddings : <code>{esc(EMBEDDING_MODEL.split("/")[-1])}</code><br>'
        f'LLM : <code>{esc(model_name(provider))}</code> ({provider})<br>'
        f'Seuil de similarité : <code>{MIN_SIMILARITY}</code></div>', unsafe_allow_html=True)

# ---------- En-tête ----------
st.markdown(
    f'<div class="cg-hero"><h1>CyberGuard</h1>'
    f'<p>Posez une question de cybersécurité. La réponse s\'appuie uniquement sur les guides '
    f'officiels de l\'ANSSI et de cybermalveillance.gouv.fr, et chaque information renvoie à sa source.</p></div>'
    f'</div>', unsafe_allow_html=True)


def evidence_html(sources: list[dict]) -> str:
    """Chaîne de preuves : chaque source avec sa page et sa similarité."""
    rows = "".join(
        f'<div class="cg-src"><span class="n">[{s["n"]}]</span>'
        f'<span class="doc" title="{esc(s["source"])}">{esc(s["source"])}</span>'
        f'<span class="page">page {s["page"]}</span>'
        f'<span class="cg-bar"><i style="width:{max(0, min(1, s["score"])) * 100:.0f}%"></i></span>'
        f'<span class="score">{s["score"]:.2f}</span></div>'
        for s in sources)
    return f'<div class="cg-evidence"><div class="cg-evidence-title">Sources consultées</div>{rows}</div>'


def chunks_html(chunks: list[dict]) -> str:
    """Diagnostic : Top-k chunks récupérés, avec score et statut par rapport au seuil."""
    cards = []
    for i, c in enumerate(chunks, start=1):
        ok = c["score"] >= MIN_SIMILARITY
        status = ('<span class="cg-ok">retenu</span>' if ok
                  else '<span class="cg-low">sous le seuil, écarté</span>')
        cards.append(
            f'<div class="cg-chunk"><div class="cg-chunk-head">'
            f'<b>#{i} {esc(c["source"])}, page {c["page"]}</b>'
            f'<span>score {c["score"]:.3f}, {status}</span></div>'
            f'<div class="cg-bar{"" if ok else " low"}" style="margin-bottom:.5rem">'
            f'<i style="width:{max(0, min(1, c["score"])) * 100:.0f}%"></i></div>'
            f'<div class="cg-id">{esc(c["chunk_id"])}</div>'
            f'<div class="cg-chunk-text">{esc(c["text"])}</div></div>')
    return "".join(cards)


def show_turn(i: int, turn: dict, show_chunks: bool) -> None:
    """Affiche un échange : question, réponse (ou refus), sources et diagnostic."""
    st.markdown(f'<div class="cg-question">{esc(turn["question"])}</div>', unsafe_allow_html=True)
    if turn["sources"]:
        with st.container(key=f"answer-{i}"):
            st.markdown(f'<div class="cg-meta"><span>Réponse</span>'
                        f'<span class="cg-tag">{esc(turn.get("llm", ""))}</span></div>',
                        unsafe_allow_html=True)
            st.markdown(turn["answer"])
            st.markdown(evidence_html(turn["sources"]), unsafe_allow_html=True)
    else:
        with st.container(key=f"refusal-{i}"):
            st.markdown(f'<div class="cg-refusal"><div class="cg-refusal-title">Hors corpus</div>'
                        f'<p>{esc(turn["answer"])}</p>'
                        f'<small>Aucune source n\'est citée. Reformulez la question ou posez-en une '
                        f'liée aux guides du corpus.</small></div>', unsafe_allow_html=True)
    if show_chunks:
        with st.expander(f"Diagnostic : Top-{len(turn['chunks'])} passages récupérés"):
            st.markdown(chunks_html(turn["chunks"]), unsafe_allow_html=True)
            if turn.get("prompt"):
                st.markdown("**Prompt envoyé au LLM**")
                st.code(turn["prompt"], language="text")


# ---------- Écran d'accueil (aucun échange) ----------
if not st.session_state.history:
    st.markdown('<div class="cg-empty"><h3>Par où commencer ?</h3>'
                '<p>Choisissez une question ou écrivez la vôtre en bas de la page.</p></div>',
                unsafe_allow_html=True)
    for row in range(0, len(EXAMPLES), 2):
        for j, col in zip(range(row, row + 2), st.columns(2)):
            with col:
                if st.button(EXAMPLES[j], key=f"ex-{j}", use_container_width=True):
                    st.session_state.pending = EXAMPLES[j]
                    st.rerun()

# ---------- Historique de la session ----------
for i, turn in enumerate(st.session_state.history):
    show_turn(i, turn, diagnostic)



# ---------- Nouvelle question : étapes 6 (retrieval) à 8 (génération) ----------
question = st.chat_input("Posez votre question de cybersécurité…") or st.session_state.pop("pending", None)
if question:
    with st.spinner("Recherche dans les guides et rédaction de la réponse…"):
        try:
            chunks = retrieve(question, k=top_k)
            result = generate_answer(question, chunks, provider=provider)
            st.session_state.history.append({"question": question, "chunks": chunks, **result})
            st.rerun()
        except Exception as e:
            st.error(f"La réponse n'a pas pu être générée : {e}")