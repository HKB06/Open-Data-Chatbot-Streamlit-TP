"""Module chatbot pour interroger les données."""

import json
import os

import pandas as pd
from dotenv import load_dotenv
from litellm import completion

load_dotenv()


class DataChatbot:
    """Chatbot pour interroger les données en langage naturel."""

    def __init__(self, df: pd.DataFrame, model: str | None = None):
        # Permet de surcharger le modèle via une variable d'environnement,
        # pratique pour utiliser Ollama en local sans modifier le code.
        # Par défaut on utilise un modèle Ollama déjà installé : "mistral:latest".
        env_model = os.getenv("LITELLM_MODEL")
        self.model = model or env_model or "ollama/mistral:latest"

        self.df = df
        self.context = self._build_context()
        self.history: list[dict[str, str]] = []

    def _build_context(self) -> str:
        """Construit le contexte des données pour l'IA."""
        # échantillon + stats générales du dataset pour aider le modèle
        sample = self.df.head(5).to_string()

        # describe() peut planter si aucune colonne numérique : on gère le cas
        try:
            stats = self.df.describe(include="all").to_string()
        except Exception:
            stats = "Aucune statistique disponible (describe() a échoué)."

        return f"""
Tu es un assistant data qui aide à analyser un dataset.

STRUCTURE DU DATASET :
- Colonnes : {list(self.df.columns)}
- Types : {self.df.dtypes.to_dict()}
- Nombre de lignes : {len(self.df)}

ÉCHANTILLON :
{sample}

STATISTIQUES :
{stats}

Tu peux :
1. Répondre à des questions sur les données
2. Proposer des analyses
3. Générer du code Python pour manipuler les données
4. Expliquer les tendances observées

Sois concis et précis dans tes réponses.
Réponds en français.
"""

    def chat(self, user_message: str) -> str:
        """
        Envoie un message au chatbot et retourne la réponse.

        Args:
            user_message: Question de l'utilisateur

        Returns:
            Réponse du chatbot
        """
        # Ajouter le contexte au premier message
        messages: list[dict[str, str]] = [
            {"role": "system", "content": self.context},
        ]

        # Ajouter l'historique
        messages.extend(self.history)

        # Ajouter le nouveau message
        messages.append({"role": "user", "content": user_message})

        try:
            response = completion(
                model=self.model,
                messages=messages,
            )

            # suivant la version de LiteLLM, l'accès peut être légèrement différent
            assistant_message = response.choices[0].message.content  # type: ignore[attr-defined]

            # Mettre à jour l'historique
            self.history.append({"role": "user", "content": user_message})
            self.history.append({"role": "assistant", "content": assistant_message})

            # Limiter l'historique à 10 échanges (20 messages)
            if len(self.history) > 20:
                self.history = self.history[-20:]

            return assistant_message

        except Exception as e:  # pragma: no cover - simple message d'erreur
            return f"Erreur lors de l'appel au modèle : {str(e)}"

    def reset(self) -> None:
        """Réinitialise l'historique de conversation."""
        self.history = []


