"""Application Gradio - Dashboard Open Data."""

from pathlib import Path

import gradio as gr
import pandas as pd
import plotly.express as px

from utils.chatbot import DataChatbot
from utils.data import load_data

# Charger les données
data_path = Path("data/processed")
parquet_files = list(data_path.glob("*.parquet"))
df = load_data(parquet_files[0]) if parquet_files else pd.DataFrame()


def get_stats() -> str:
    """Retourne les statistiques de base du dataset affichées en Markdown."""
    return f"""
📊 **Statistiques du dataset**
- Nombre de lignes : {len(df):,}
- Nombre de colonnes : {len(df.columns)}
- Colonnes : {', '.join(df.columns[:10])}{'...' if len(df.columns) > 10 else ''}
"""


def create_chart(chart_type: str, x_col: str, y_col: str | None = None):
    """Crée un graphique selon le type choisi."""
    if df.empty or not x_col:
        return None

    if chart_type == "Histogramme":
        fig = px.histogram(df, x=x_col, title=f"Distribution de {x_col}")
    elif chart_type == "Bar Chart" and y_col:
        agg = df.groupby(x_col)[y_col].mean().reset_index().nlargest(15, y_col)
        fig = px.bar(agg, x=x_col, y=y_col, title=f"{y_col} par {x_col}")
    elif chart_type == "Scatter" and y_col:
        sample_df = df.sample(min(1000, len(df))) if len(df) > 0 else df
        fig = px.scatter(sample_df, x=x_col, y=y_col, title=f"{y_col} en fonction de {x_col}")
    else:
        fig = px.histogram(df, x=x_col, title=f"Distribution de {x_col}")

    return fig


def filter_and_show(column: str, value: str):
    """Filtre les données et affiche le résultat."""
    if df.empty:
        return pd.DataFrame()

    if not column or not value:
        return df.head(50)

    filtered = df[df[column].astype(str).str.contains(value, case=False, na=False)]
    return filtered.head(50)


# Initialiser le chatbot
chatbot = DataChatbot(df)


def chat_response(message: str, history: list[list[str]]):
    """Fonction de réponse pour le chatbot Gradio."""
    response = chatbot.chat(message)
    return response


# Interface Gradio
with gr.Blocks(title="Open Data Explorer", theme=gr.themes.Soft()) as app:
    gr.Markdown("# 📊 Open Data Explorer")
    gr.Markdown("*Explorez vos données Open Data de manière interactive*")

    with gr.Row():
        with gr.Column():
            gr.Markdown(get_stats())

    with gr.Tabs():
        with gr.TabItem("📈 Visualisations"):
            with gr.Row():
                chart_type = gr.Dropdown(
                    choices=["Histogramme", "Bar Chart", "Scatter"],
                    value="Histogramme",
                    label="Type de graphique",
                )
                x_column = gr.Dropdown(
                    choices=df.columns.tolist(),
                    label="Colonne X",
                )
                y_column = gr.Dropdown(
                    choices=df.select_dtypes(include=["number"]).columns.tolist(),
                    label="Colonne Y (optionnel)",
                )

            plot_btn = gr.Button("Générer le graphique", variant="primary")
            chart_output = gr.Plot()

            plot_btn.click(
                fn=create_chart,
                inputs=[chart_type, x_column, y_column],
                outputs=chart_output,
            )

        with gr.TabItem("🔍 Filtrer"):
            with gr.Row():
                filter_col = gr.Dropdown(
                    choices=df.columns.tolist(),
                    label="Colonne à filtrer",
                )
                filter_val = gr.Textbox(label="Valeur recherchée")

            filter_btn = gr.Button("Filtrer", variant="primary")
            data_output = gr.Dataframe(label="Résultats")

            filter_btn.click(
                fn=filter_and_show,
                inputs=[filter_col, filter_val],
                outputs=data_output,
            )

        with gr.TabItem("📋 Données"):
            gr.Dataframe(value=df.head(100), label="Aperçu des données")

        with gr.TabItem("🤖 Assistant"):
            gr.Markdown("### Posez vos questions sur les données")

            chatbot_interface = gr.ChatInterface(
                fn=chat_response,
                title="",
                examples=[
                    "Quelles sont les principales tendances dans ces données ?",
                    "Donne-moi les statistiques clés",
                    "Quelles colonnes ont le plus de valeurs manquantes ?",
                    "Propose-moi 3 visualisations intéressantes",
                ],
                retry_btn=None,
                undo_btn=None,
            )


if __name__ == "__main__":
    app.launch()


