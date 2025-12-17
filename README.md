# TP3 — Application Data Interactive avec Chatbot

Ce projet correspond au TP3 du module **Open Data & IA** (IPSSI).
Il propose une application de visualisation de données avec **Streamlit** ou **Gradio**, et un **chatbot** basé sur un LLM (LiteLLM).

## ✅ Objectifs pédagogiques couverts

- **Visualisations interactives** avec Plotly (histogrammes, bar chart, pie chart, heatmap…)
- **Application data** avec Streamlit **et/ou** Gradio
- **Intégration d’un chatbot LLM** pour interroger le dataset en langage naturel
- Structure de projet propre et réutilisable

## 📁 Structure du projet

```text
tp3-app/
├── .env                      # Config LiteLLM (Ollama local et/ou clés API externes)
├── pyproject.toml            # Dépendances (gérées avec uv ou pip)
├── app_streamlit.py          # Application Streamlit (option A)
├── app_gradio.py             # Application Gradio (option B)
├── .streamlit/
│   └── config.toml           # Thème personnalisé Streamlit
├── utils/
│   ├── __init__.py
│   ├── data.py               # Chargement + filtres sur les données
│   ├── charts.py             # Fonctions Plotly pour les graphiques
│   └── chatbot.py            # Classe DataChatbot (LiteLLM)
└── data/
    └── processed/
        └── votre_dataset.parquet   # Fichier issu du TP2 (à ajouter manuellement)
```

## 🧩 Installation des dépendances

Avec **uv** (conseillé dans le sujet) :

```bash
uv sync
```

Ou avec **pip** classique :

```bash
pip install streamlit gradio plotly altair duckdb litellm python-dotenv pandas
```

## 🔑 Configuration du LLM (LiteLLM)

Deux possibilités :

- **Ollama en local (comme dans ce TP)** → pas de clé API externe obligatoire.
- **Fournisseur externe** (OpenAI, Gemini, etc.) → nécessite une clé API.

Dans le fichier `.env` (non versionné), tu peux par exemple :

```bash
# Option 1 : laisser Ollama en local par défaut
# (aucune variable obligatoire si Ollama tourne sur http://127.0.0.1:11434)

# Option 2 : surcharger le modèle utilisé par LiteLLM
LITELLM_MODEL="ollama/mistral:latest"

# Option 3 : utiliser un provider externe
# OPENAI_API_KEY="ta_cle_api_ici"
# GEMINI_API_KEY="ta_cle_gemini_ici"
```

Le modèle utilisé par défaut dans `DataChatbot` est actuellement :

- `"ollama/mistral:latest"` (modifiable dans `utils/chatbot.py`)

## 🚀 Lancer les applications

### Option A — Streamlit

```bash
uv run streamlit run app_streamlit.py
```

Fonctionnalités :
- Filtres dynamiques sur quelques colonnes catégorielles
- Métriques globales (nb de lignes, colonnes, moyenne d’une variable)
- Histogramme sur une colonne numérique
- Comparaison par catégorie (bar chart + pie chart)
- Matrice de corrélation (heatmap)
- Affichage des données brutes
- Chatbot intégré (bloc "🤖 Assistant Data")

### Option B — Gradio

```bash
uv run python app_gradio.py
```

Fonctionnalités :
- Statistiques générales du dataset
- Visualisations (Histogramme, Bar Chart, Scatter)
- Filtrage sur une colonne donnée
- Aperçu des données
- Onglet **Assistant** avec le chatbot

## ✅ Checklist pour le rendu

- [ ] L’application se lance sans erreur (`app_streamlit.py` ou `app_gradio.py`)
- [ ] Le fichier Parquet du TP2 est bien dans `data/processed/`
- [ ] Les filtres fonctionnent et modifient bien les graphiques / le tableau
- [ ] Au moins 3 types de graphiques interactifs sont disponibles
- [ ] Le chatbot répond (au moins simplement) aux questions sur les données
- [ ] Le code est lisible, commenté et organisé par modules (`utils/*`)

## 📝 Comment expliquer le TP à ton prof

- **Organisation** : le projet est découpé en `data.py` (chargement + filtres), `charts.py` (graphiques Plotly réutilisables) et `chatbot.py` (logique IA), ce qui respecte la consigne d’un code modulaire et propre.
- **Visualisations** : tu peux montrer les fonctions `create_histogram`, `create_bar_chart`, `create_pie_chart`, `create_heatmap` qui sont appelées depuis `app_streamlit.py` / `app_gradio.py`.
- **Chatbot** : `DataChatbot` construit un **contexte** à partir de la structure du DataFrame (`colonnes`, `types`, `describe()`, `head()`) puis envoie les messages à LiteLLM ; l’historique est mémorisé pour avoir une vraie conversation.
- **UX** : Streamlit utilise un thème personnalisé (`.streamlit/config.toml`) et des sections claires (filtres, visualisations, données, chatbot), ce qui rend l’interface propre et intuitive.


