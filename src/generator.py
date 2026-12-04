"""Étapes 7 et 8 — Context Augmentation & Answer Generation.

Deux fournisseurs de LLM sont supportés :
- Groq   : API en ligne (clé GROQ_API_KEY dans .env)
- Ollama : modèle exécuté en local (aucune clé, serveur Ollama lancé)
"""
import json
import urllib.error
import urllib.request

from src.config import (GROQ_API_KEY, GROQ_MODEL, LLM_PROVIDER, MIN_SIMILARITY,
                        NO_ANSWER_MESSAGE, OLLAMA_MODEL, OLLAMA_URL, TEMPERATURE)

SYSTEM_PROMPT = (
    "Tu es un assistant spécialisé en cybersécurité et bonnes pratiques informatiques. "
    "Tu réponds en français, uniquement à partir du CONTEXTE fourni. "
    "N'utilise aucune connaissance extérieure. "
    "Après chaque information, cite sa source au format [n] correspondant au numéro de l'extrait. "
    f"Si le contexte ne permet pas de répondre, réponds exactement : « {NO_ANSWER_MESSAGE} »"
)

PROMPT_TEMPLATE = """CONTEXTE :
{context}

QUESTION : {question}

Consignes : réponds de façon claire et concise, en t'appuyant uniquement sur les extraits
ci-dessus, et cite les extraits utilisés avec leur numéro [n].

RÉPONSE :"""


def filter_relevant(chunks: list[dict], min_similarity: float = MIN_SIMILARITY) -> list[dict]:
    """Garde uniquement les chunks dont la similarité dépasse le seuil."""
    return [c for c in chunks if c["score"] >= min_similarity]


def build_prompt(question: str, chunks: list[dict]) -> str:
    """Étape 7 — construit le prompt augmenté : extraits numérotés + question."""
    context = "\n\n".join(
        f"[{i}] (source : {c['source']}, page {c['page']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )
    return PROMPT_TEMPLATE.format(context=context, question=question)


def model_name(provider: str) -> str:
    """Identifiant du modèle utilisé pour un fournisseur donné."""
    return GROQ_MODEL if provider == "groq" else OLLAMA_MODEL


def call_groq(messages: list[dict]) -> str:
    """Appelle un LLM hébergé par Groq (API en ligne)."""
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY manquante : ajoutez-la dans le fichier .env")
    from groq import Groq
    client = Groq(api_key=GROQ_API_KEY)
    completion = client.chat.completions.create(
        model=GROQ_MODEL, temperature=TEMPERATURE, messages=messages,
    )
    return completion.choices[0].message.content.strip()


def call_ollama(messages: list[dict]) -> str:
    """Appelle un LLM local via l'API HTTP d'Ollama (http://localhost:11434)."""
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": TEMPERATURE},
    }).encode("utf-8")
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat", data=payload,
        headers={"Content-Type": "application/json"},
    )
    # Serveur local : on ignore un éventuel proxy système
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=300) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Erreur Ollama : {detail} "
                           f"(modèle installé ? `ollama pull {OLLAMA_MODEL}`)") from e
    except urllib.error.URLError as e:
        raise RuntimeError("Ollama injoignable : vérifiez qu'Ollama est installé "
                           "et lancé (http://localhost:11434).") from e
    return data["message"]["content"].strip()


def call_llm(messages: list[dict], provider: str = LLM_PROVIDER) -> str:
    """Envoie les messages au fournisseur choisi : "groq" ou "ollama"."""
    if provider == "groq":
        return call_groq(messages)
    if provider == "ollama":
        return call_ollama(messages)
    raise ValueError(f"Fournisseur LLM inconnu : {provider}")


def generate_answer(question: str, chunks: list[dict],
                    provider: str = LLM_PROVIDER) -> dict:
    """Étape 8 — génère la réponse contextualisée et la liste des sources.

    Si aucun chunk n'est suffisamment pertinent, le LLM n'est pas appelé
    et l'application signale l'insuffisance d'information.
    """
    llm = f"{provider} : {model_name(provider)}"
    relevant = filter_relevant(chunks)
    if not relevant:
        return {"answer": NO_ANSWER_MESSAGE, "sources": [], "prompt": None, "llm": llm}

    prompt = build_prompt(question, relevant)
    answer = call_llm(
        [{"role": "system", "content": SYSTEM_PROMPT},
         {"role": "user", "content": prompt}],
        provider=provider,
    )

    # Si le LLM indique lui-même l'insuffisance, on n'affiche aucune source
    if NO_ANSWER_MESSAGE[:40] in answer:
        return {"answer": NO_ANSWER_MESSAGE, "sources": [], "prompt": prompt, "llm": llm}

    sources = [
        {"n": i, "source": c["source"], "page": c["page"], "score": c["score"]}
        for i, c in enumerate(relevant, start=1)
    ]
    return {"answer": answer, "sources": sources, "prompt": prompt, "llm": llm}
