<div align="center">

#  Assistant documentaire RAG — Cybersécurité

**Application de question-réponse fondée sur le *Retrieval-Augmented Generation* (RAG)**
qui répond aux questions de cybersécurité **uniquement à partir de guides officiels**
(ANSSI, cybermalveillance.gouv.fr) et **cite ses sources** (document + page).

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Interface-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![ChromaDB](https://img.shields.io/badge/Vector%20store-ChromaDB-4B32C3)
![Sentence Transformers](https://img.shields.io/badge/Embeddings-Sentence%20Transformers-F7931E)
![Groq](https://img.shields.io/badge/LLM-Groq%20API-F55036)
![Ollama](https://img.shields.io/badge/LLM-Ollama%20(local)-000000)

*Mini-projet — Module **Prompt Engineering & Agentic IA** — 5ème année Génie Informatique DS — AU 2026/2027*

**Réalisé par : <Rouatbi Hedil >**

</div>

---

##  Sommaire

1. [Présentation](#-présentation)
2. [Démonstration](#-démonstration)
3. [Fonctionnalités](#-fonctionnalités)
4. [Corpus documentaire](#-corpus-documentaire)
5. [Architecture du pipeline RAG](#-architecture-du-pipeline-rag)
6. [Détail des 8 étapes](#-détail-des-8-étapes)
7. [Choix techniques](#-choix-techniques)
8. [Structure du dépôt](#-structure-du-dépôt)
9. [Installation](#-installation)
10. [Configuration](#-configuration)
11. [Lancement](#-lancement)
12. [Utilisation de l'interface](#-utilisation-de-linterface)
13. [Évaluation et résultats](#-évaluation-et-résultats)
14. [Limites et améliorations](#-limites-et-améliorations)
15. [Dépannage](#-dépannage)
16. [Sécurité](#-sécurité)
17. [Sources et licences](#-sources-et-licences)

---

##  Présentation

### Problématique
Les employés et dirigeants de TPE/PME sont les premières cibles des cyberattaques
(rançongiciels, hameçonnage), mais les bonnes pratiques sont dispersées dans de
nombreux guides officiels, longs et techniques.

### Solution
Un **assistant documentaire intelligent** qui :
- **recherche** les passages pertinents dans un corpus de guides officiels ;
- **génère** une réponse claire avec un LLM, **uniquement à partir de ces passages** ;
- **cite ses sources** (document, page, score de similarité) pour que chaque réponse soit vérifiable ;
- **refuse de répondre** lorsque le corpus ne contient pas l'information, au lieu d'inventer.

> Une application qui interrogerait directement un LLM risquerait d'halluciner.
> Le RAG ancre chaque réponse dans des documents de référence.

---

##  Démonstration

| Interface principale | Mode diagnostic (Top-k chunks) |
|---|---|
| ![Interface](docs/interface.png) | ![Diagnostic](docs/diagnostic.png) |

> Captures à placer dans le dossier `docs/`.

**Exemple d'échange**

> **Question :** Que faire si l'on a reçu un message d'hameçonnage sans y avoir répondu ?
>
> **Réponse :** Signaler le message à Signal Spam (signal-spam.fr) et signaler l'adresse
> du site frauduleux à Phishing Initiative [2] …
>
> **Sources :** `fiche_hameconnage.pdf` — page 1 (similarité 0.62) · `anssi_guide_tpe_pme.pdf` — page 10 (similarité 0.63)

---

##  Fonctionnalités

| Fonctionnalité | Description |
|---|---|
|  **Question-réponse** | Saisie libre d'une question en français, réponse générée en quelques secondes. |
|  **Citations des sources** | Chaque réponse affiche les documents utilisés, la **page** et le **score de similarité**. Les extraits sont référencés `[n]` dans le texte. |
|  **Mode diagnostic** | Affiche les **Top-k chunks récupérés** (source, page, identifiant, score, texte) et le **prompt exact** envoyé au LLM. |
|  **Gestion du hors-corpus** | Message explicite *« Je ne trouve pas d'information suffisante dans le corpus documentaire… »* et aucune source affichée. |
|  **Historique de session** | Tous les échanges sont conservés pendant la session (bouton pour effacer). |
|  **Deux LLM au choix** | **Groq** (API en ligne, rapide) ou **Ollama** (local, confidentiel), sélectionnable dans l'interface. |
|  **Top-k réglable** | Nombre de chunks récupérés ajustable de 1 à 10. |
|  **Corpus visible** | La barre latérale liste les documents indexés, le nombre de vecteurs et les modèles utilisés. |

---

##  Corpus documentaire

**Thématique :** cybersécurité et bonnes pratiques informatiques pour les organisations et les particuliers.

| Fichier (`data/`) | Document | Éditeur | Pages | Taille | Source |
|---|---|---|:---:|:---:|---|
| `anssi_guide_rancongiciels.pdf` | Attaques par rançongiciels, tous concernés — Comment les anticiper et réagir en cas d'incident ? | ANSSI / DACG | 21 | 964 Ko | [PDF](https://cyber.gouv.fr/sites/default/files/2020/09/anssi-guide-attaques_par_rancongiciels_tous_concernes-v1.0.pdf) |
| `anssi_guide_tpe_pme.pdf` | La cybersécurité pour les TPE/PME en 13 questions | ANSSI / DGE | 19 | 464 Ko | [PDF](https://draaf.grand-est.agriculture.gouv.fr/IMG/pdf/20221001_anssi-guide-tpe_pme-2.pdf) |
| `fiche_hameconnage.pdf` | Fiche réflexe — Hameçonnage | cybermalveillance.gouv.fr | 2 | 579 Ko | [PDF](https://www.cybermalveillance.gouv.fr/medias/2026/02/260129_FicheReflexe_Hameconnage.pdf) |
| `fiche_mises_a_jour.pdf` | Fiche pratique — Les mises à jour | cybermalveillance.gouv.fr | 2 | 391 Ko | [PDF](https://www.cybermalveillance.gouv.fr/medias/2019/11/Fiche-mises-a-jour.pdf) |
| `fiche_mots_de_passe.pdf` | Fiche pratique — Mots de passe | cybermalveillance.gouv.fr | 2 | 838 Ko | [PDF](https://www.cybermalveillance.gouv.fr/medias/2023/04/260505_FichePratique_MotsDePasse.pdf) |
| | **Total** | | **46** | **3,2 Mo** | |

- Tous les documents sont **publics**, en **français**, au format **PDF avec texte extractible** (aucun OCR nécessaire).
- Le guide rançongiciels présente **deux pages imprimées par page PDF** : l'application cite le numéro de page **du fichier PDF**.

---

##  Architecture du pipeline RAG

```mermaid
flowchart LR
    subgraph IDX["Indexation — python ingest.py (une seule fois)"]
        A[📄 PDF<br/>data/] --> B[1. Loading<br/>PyMuPDF]
        B --> C[2. Preprocessing<br/>clean_text]
        C --> D[3. Chunking<br/>800 / 150 car.]
        D --> E[4. Embeddings<br/>MiniLM-L12 · 384 d]
        E --> F[(5. ChromaDB<br/>HNSW · cosinus)]
    end
    subgraph QA["Question-réponse — streamlit run app.py"]
        Q[ Question] --> G[6. Retrieval<br/>Top-k = 4, seuil 0,30]
        F --> G
        G --> H[7. Augmentation<br/>prompt + extraits n]
        H --> I[8. Génération<br/>Groq ou Ollama]
        I --> R[ Réponse + sources]
    end
```

**Deux phases :**
1. **Indexation** (`ingest.py`) : les PDF sont chargés, nettoyés, découpés, vectorisés et stockés dans ChromaDB. Cette phase est exécutée une seule fois (ou après modification du corpus).
2. **Question-réponse** (`app.py`) : à chaque question, les chunks les plus proches sont récupérés, insérés dans le prompt, puis le LLM génère la réponse sourcée.

---

##  Détail des 8 étapes

| # | Étape | Fichier | Fonction(s) | Réalisation |
|:-:|---|---|---|---|
| 1 | **Loading** | `src/loader.py` | `load_documents()`, `describe_documents()` | Lecture de chaque PDF de `data/` **page par page** avec PyMuPDF ; chaque page conserve `source` et `page`. |
| 2 | **Parsing & Preprocessing** | `src/preprocessing.py` | `clean_text()`, `preprocess_documents()` | Nettoyage du texte extrait, suppression des pages vides (< 30 caractères). |
| 3 | **Chunking & Metadata** | `src/chunking.py` | `chunk_documents()` | Découpage récursif (800 caractères, chevauchement 150) avec métadonnées `source`, `page`, `chunk_id`. |
| 4 | **Embeddings** | `src/indexing.py` | `get_embedding_model()`, `embed_texts()` | Vecteurs normalisés de dimension 384 (modèle multilingue). |
| 5 | **Indexing & Storage** | `src/indexing.py` | `get_collection()`, `embed_and_index()` | Stockage persistant dans ChromaDB (`chroma_db/`), index HNSW, distance cosinus. |
| 6 | **Retrieval** | `src/retriever.py` | `retrieve()` | Vectorisation de la question avec le même modèle et recherche des Top-k chunks (score = 1 − distance cosinus). |
| 7 | **Context Augmentation** | `src/generator.py` | `filter_relevant()`, `build_prompt()` | Filtrage par seuil de similarité puis construction du prompt avec extraits numérotés. |
| 8 | **Answer Generation** | `src/generator.py` | `generate_answer()`, `call_llm()`, `call_groq()`, `call_ollama()` | Appel du LLM choisi et retour de la réponse avec la liste des sources. |
| — | Orchestration | `ingest.py` | `main()` | Enchaîne les étapes 1 à 5 et affiche les résultats intermédiaires. |
| — | Interface | `app.py` | — | Interface Streamlit (étapes 6 à 8, historique, diagnostic). |

### Étape 2 — Problèmes constatés et traitements

| Problème dans le texte brut | Traitement dans `clean_text()` |
|---|---|
| Retours à la ligne au milieu des phrases (mise en page en colonnes) | Fusion des lignes internes aux paragraphes, conservation des vrais paragraphes |
| Apostrophes typographiques `’` et espaces insécables | Remplacement par `'` et espaces simples |
| Ligatures `ﬁ`, `ﬂ`, puces spéciales | Remplacement par les caractères standards |
| Mots coupés par une césure (`sécu-\nrité`) | Recollage des mots |
| Caractères de contrôle, espaces multiples | Suppression / réduction |
| Encodages Unicode variables | Normalisation NFC |

### Étape 3 — Paramètres de chunking

| Paramètre | Valeur |
|---|---|
| Outil | `RecursiveCharacterTextSplitter` (LangChain Text Splitters) |
| `chunk_size` | **800** caractères |
| `chunk_overlap` | **150** caractères |
| Séparateurs (par priorité) | `\n\n` → `\n` → `. ` → espace |
| Granularité | Page par page (pour conserver le numéro de page) |
| **Nombre de chunks** | **205** |
| Métadonnées | `source`, `page`, `chunk_id` (ex. `anssi_guide_rancongiciels.pdf_p1_c0`) |

### Étapes 7 et 8 — Prompt utilisé

**Prompt système :**
```text
Tu es un assistant spécialisé en cybersécurité et bonnes pratiques informatiques.
Tu réponds en français, uniquement à partir du CONTEXTE fourni.
N'utilise aucune connaissance extérieure.
Après chaque information, cite sa source au format [n] correspondant au numéro de l'extrait.
Si le contexte ne permet pas de répondre, réponds exactement :
« Je ne trouve pas d'information suffisante dans le corpus documentaire pour répondre à cette question. »
```

**Prompt utilisateur (template) :**
```text
CONTEXTE :
[1] (source : fiche_hameconnage.pdf, page 1)
<texte du chunk>

[2] (source : anssi_guide_tpe_pme.pdf, page 10)
<texte du chunk>

QUESTION : {question}

Consignes : réponds de façon claire et concise, en t'appuyant uniquement sur les extraits
ci-dessus, et cite les extraits utilisés avec leur numéro [n].

RÉPONSE :
```

### Gestion des questions hors corpus — double garde-fou

1. **Avant le LLM :** si aucun chunk n'atteint le seuil de similarité (**0,30**), le LLM n'est **pas appelé** et le message d'insuffisance est affiché directement.
2. **Dans le LLM :** le prompt système impose de renvoyer ce même message si les extraits ne permettent pas de répondre.

Dans les deux cas, **aucune source n'est affichée**, ce qui évite toute citation inventée.

---

##  Choix techniques

| Composant | Outil retenu | Justification |
|---|---|---|
| Langage | **Python 3.10+** | Imposé ; écosystème NLP/IA le plus complet. |
| Extraction PDF | **PyMuPDF** | Très rapide, extraction fiable page par page, numéro de page conservé. |
| Chunking | **LangChain Text Splitters** | Découpage récursif qui respecte paragraphes et phrases ; standard reconnu. |
| Embeddings | **Sentence Transformers** — `paraphrase-multilingual-MiniLM-L12-v2` | Gratuit, exécuté **en local**, **multilingue** (corpus en français), léger (384 dimensions), rapide sur CPU. |
| Vector store | **ChromaDB** | Persistant sur disque, simple à intégrer, index HNSW, métadonnées natives. |
| LLM en ligne | **Groq API** — `openai/gpt-oss-120b` | Gratuit, très rapide (1 à 2 s), grand modèle de bonne qualité en français. |
| LLM local | **Ollama** — `llama3.1:8b` | 100 % local : aucune clé, aucune donnée envoyée sur Internet, fonctionne hors ligne. |
| Interface | **Streamlit** | Interface web en Python pur : chat, historique, barre latérale, composants de diagnostic. |
| Configuration | **python-dotenv** | Clés et paramètres dans un fichier `.env` non versionné. |

**Pourquoi deux LLM ?** Groq offre la meilleure qualité et la meilleure vitesse ;
Ollama garantit la confidentialité et le fonctionnement hors ligne. Le retrieval étant
identique, l'interface permet de **comparer directement** les deux générations.

---

##  Structure du dépôt

```
rag-cybersecurite/
├── data/                         # Corpus documentaire (5 PDF)
│   ├── anssi_guide_rancongiciels.pdf
│   ├── anssi_guide_tpe_pme.pdf
│   ├── fiche_hameconnage.pdf
│   ├── fiche_mises_a_jour.pdf
│   └── fiche_mots_de_passe.pdf
├── src/
│   ├── __init__.py
│   ├── config.py                 # Paramètres centralisés (chunking, Top-k, modèles, seuil)
│   ├── loader.py                 # Étape 1 — Loading
│   ├── preprocessing.py          # Étape 2 — Parsing & Preprocessing
│   ├── chunking.py               # Étape 3 — Chunking & Metadata
│   ├── indexing.py               # Étapes 4-5 — Embeddings, Indexing & Storage
│   ├── retriever.py              # Étape 6 — Retrieval
│   └── generator.py              # Étapes 7-8 — Augmentation & Generation (Groq / Ollama)
├── docs/                         # Captures d'écran du README
├── ingest.py                     # Construction de l'index (étapes 1 à 5)
├── app.py                        # Interface Streamlit (étapes 6 à 8)
├── requirements.txt              # Dépendances Python
├── .env.example                  # Modèle de configuration (sans clé)
├── .gitignore                    # Exclut .env, venv/, chroma_db/, __pycache__/
└── README.md
```

---

##  Installation

### Prérequis
- **Python 3.10 à 3.12** ([python.org](https://www.python.org/downloads/))
- **Git** ([git-scm.com](https://git-scm.com/))
- Au moins **un** des deux LLM :
  - **Groq** : clé API gratuite sur [console.groq.com/keys](https://console.groq.com/keys) ;
  - **Ollama** : installé depuis [ollama.com](https://ollama.com), avec un modèle téléchargé (`ollama pull llama3.1:8b`).

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/<utilisateur>/rag-cybersecurite.git
cd rag-cybersecurite

# 2. Créer et activer un environnement virtuel
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows PowerShell
# venv\Scripts\activate            # Windows CMD
# source venv/bin/activate         # macOS / Linux

# 3. Installer les dépendances
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Créer le fichier de configuration
copy .env.example .env             # Windows
# cp .env.example .env             # macOS / Linux
```

> 💡 Sous PowerShell, si l'activation est bloquée :
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

---

##  Configuration

Ouvrir `.env` et renseigner :

```ini
# Fournisseur par défaut : groq ou ollama (modifiable dans l'interface)
LLM_PROVIDER=groq

# Groq (API en ligne)
GROQ_API_KEY=votre_cle_groq_ici
GROQ_MODEL=openai/gpt-oss-120b

# Ollama (local)
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
```

Les paramètres du pipeline sont centralisés dans `src/config.py` :

| Paramètre | Valeur | Rôle |
|---|---|---|
| `CHUNK_SIZE` | 800 | Taille d'un chunk (caractères) |
| `CHUNK_OVERLAP` | 150 | Chevauchement entre chunks |
| `EMBEDDING_MODEL` | `paraphrase-multilingual-MiniLM-L12-v2` | Modèle d'embedding |
| `TOP_K` | 4 | Nombre de chunks récupérés par défaut |
| `MIN_SIMILARITY` | 0.30 | Seuil sous lequel un chunk est jugé non pertinent |
| `TEMPERATURE` | 0.1 | Faible créativité du LLM (réponses factuelles) |

---

##  Lancement

```bash
# 1. Construire l'index vectoriel (une seule fois, ou après modification des PDF)
python ingest.py

# 2. Lancer l'application
streamlit run app.py
```

L'application s'ouvre sur **http://localhost:8501**.
Au premier lancement, le modèle d'embedding (~470 Mo) est téléchargé automatiquement.

### Sortie de `python ingest.py`

```text
1. DOCUMENTS CHARGÉS
- anssi_guide_rancongiciels.pdf   21 pages   963.6 Ko
- anssi_guide_tpe_pme.pdf         19 pages   464.4 Ko
- fiche_hameconnage.pdf            2 pages   578.9 Ko
- fiche_mises_a_jour.pdf           2 pages   391.0 Ko
- fiche_mots_de_passe.pdf          2 pages   837.5 Ko
Total : 5 documents, 46 pages

2. EXTRAIT DE TEXTE AVANT / APRÈS PRÉTRAITEMENT
Pages conservées : 46 / 46

3. CHUNKING
chunk_size=800 | chunk_overlap=150 | unité=caractères
Nombre total de chunks : 205

4-5. EMBEDDINGS ET INDEXATION
Modèle d'embedding : sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
Dimension des vecteurs : 384
Vector store : ChromaDB (persistant, index HNSW, distance cosinus)
Nombre de vecteurs indexés : 205
```

---

## 🖥️ Utilisation de l'interface

**Barre latérale**
- **Fournisseur LLM** : Groq (en ligne) ou Ollama (local).
- **Top-k** : nombre de chunks récupérés (1 à 10).
- **Mode diagnostic** : affiche les chunks récupérés et le prompt.
- **Effacer l'historique** : remet la conversation à zéro.
- **Corpus indexé** : documents, nombre de vecteurs, modèles et seuil utilisés.

**Zone principale**
1. Saisir la question dans *« Votre question… »* puis valider avec Entrée.
2. Lire la réponse : les numéros `[n]` renvoient aux extraits.
3. Consulter les **Sources** (document, page, similarité) et le **modèle** utilisé.
4. En mode diagnostic, déplier **« 🔎 Diagnostic »** pour voir les chunks et le prompt.

### Exemples de questions

| Type | Question |
|---|---|
| Explicite | Que faire si l'on a reçu un message d'hameçonnage sans y avoir répondu ? |
| Explicite | Quelle initiative propose des outils de déchiffrement pour les victimes de rançongiciels ? |
| Multi-passages | Quelles mesures permettent de se protéger contre les rançongiciels ? |
| Reformulation | Mon entreprise s'est fait chiffrer tous ses fichiers et on nous demande de l'argent, que faire ? |
| Hors corpus | Quel est le prix d'un pare-feu Fortinet pour une PME ? |

---

##  Évaluation et résultats

Tests réalisés avec **Groq (`openai/gpt-oss-120b`)**, **Top-k = 4**.

| Test | Question | Résultat attendu | Retrieval | Sources | Bilan |
|---|---|---|:---:|:---:|---|
| **T1** — explicite | Message d'hameçonnage reçu sans réponse | Signal Spam + Phishing Initiative (fiche hameçonnage p. 1) | ✅ Oui | ✅ Oui | Réponse correcte et sourcée |
| **T2** — explicite | Initiative proposant des outils de déchiffrement | No More Ransom (guide rançongiciels p. 14) | ⚠️ Partiel | ✅ Oui | Passage non récupéré ; réponse fidèle au contexte mais incomplète |
| **T3** — multi-passages | Mesures de protection contre les rançongiciels | Sauvegardes, mises à jour, antivirus, cloisonnement, droits | ⚠️ Partiel | ✅ Oui | 2 documents combinés ; mélange prévention / réaction |
| **T4** — reformulation | Fichiers chiffrés + demande d'argent | Réaction à un rançongiciel (ne pas payer, plainte…) | *à compléter* | *à compléter* | *à compléter* |
| **T5** — hors corpus | Prix d'un pare-feu Fortinet | Refus | *à compléter* | *à compléter* | *à compléter* |

### Analyse

-  **Test réussi — T1 :** les 4 chunks récupérés traitent de l'hameçonnage ; la réponse cite correctement Signal Spam et Phishing Initiative avec la bonne source.
-  **Test moins satisfaisant — T2 :** le passage mentionnant *No More Ransom* (page 14) n'est récupéré **ni avec Top-k = 4, ni avec 8, ni avec 10**. La phrase se situe à la fin d'un chunk consacré à d'autres mesures (extinction des machines, supports USB), ce qui **dilue son embedding**. Le LLM reste fidèle au contexte (**aucune hallucination**) mais répond « assistance de la police » : **l'erreur vient du retrieval, pas de la génération**.
- **Comparaison des LLM (T1) :** à retrieval identique, Groq produit une réponse plus complète mais généralise certaines recommandations ; Ollama (`llama3.1:8b`) est plus concis et fidèle, mais plus lent.

---

## Limites et améliorations

| Limite observée | Amélioration proposée |
|---|---|
| La recherche purement sémantique **dilue les informations ponctuelles** situées dans des chunks multi-thèmes (T2). | **Recherche hybride** BM25 + embeddings pour capter les mots-clés exacts. |
| Un chunk de 800 caractères peut mélanger plusieurs sujets. | **Chunks plus petits** (~400 caractères) ou découpage par paragraphe / section. |
| Scores de similarité très proches entre chunks (0,75–0,76 en T3), classement peu discriminant. | **Reranking** par cross-encoder sur un Top-k élargi (ex. 20 → 4). |
| Distinction difficile entre notions proches (prévention / réaction). | Ajout de métadonnées de section (titres) et filtrage par section. |
| Réponses du LLM variables d'une exécution à l'autre. | Température 0 et évaluation automatique (ex. RAGAS) sur un jeu de questions. |

---

##  Dépannage

| Problème | Solution |
|---|---|
| `Index vide : lancez d'abord python ingest.py` | Lancer `python ingest.py` dans le dossier du projet (le dossier `chroma_db/` n'est pas versionné). |
| `ModuleNotFoundError: No module named ...` | Activer le venv puis `python -m pip install -r requirements.txt`. |
| PowerShell refuse `Activate.ps1` | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` puis `.\venv\Scripts\Activate.ps1`. |
| `GROQ_API_KEY manquante` | Créer le fichier `.env` (copie de `.env.example`) et y coller la clé. |
| Groq : `model_not_found` / modèle retiré | Choisir un modèle disponible sur [console.groq.com/docs/models](https://console.groq.com/docs/models) et le mettre dans `GROQ_MODEL`. |
| Ollama : `model '...' not found` | `ollama list` pour voir les modèles installés, puis renseigner `OLLAMA_MODEL` dans `.env` (ou `ollama pull <modèle>`). |
| `Ollama injoignable` | Lancer l'application Ollama (elle écoute sur `http://localhost:11434`). |
| Une modification de `.env` n'est pas prise en compte | Redémarrer Streamlit (Ctrl + C puis `streamlit run app.py`). |
| Avertissements `HF_TOKEN` / `symlinks` au premier lancement | Sans conséquence, peuvent être ignorés. |

---

##  Sécurité

- **Aucune clé API n'est présente dans le code ni dans le dépôt.**
- La clé est lue depuis `.env`, **exclu du versionnement** par `.gitignore` ; seul `.env.example` (sans clé) est publié.
- Avec **Ollama**, aucune donnée ne quitte la machine.

---

##  Sources et licences

- Guides de l'**ANSSI** (Agence nationale de la sécurité des systèmes d'information) — documents publics : [cyber.gouv.fr](https://cyber.gouv.fr).
- Fiches de **cybermalveillance.gouv.fr** — publiées sous **Licence Ouverte Etalab 2.0**.
- Le code de ce dépôt a été réalisé dans un cadre pédagogique.

<div align="center">

*Mini-projet RAG — Prompt Engineering & Agentic IA — 2026*

</div>