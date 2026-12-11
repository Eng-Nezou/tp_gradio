import gradio as gr
from transformers import pipeline

MODEL = "cardiffnlp/twitter-xlm-roberta-base-sentiment"
classifier = pipeline("sentiment-analysis", model=MODEL, top_k=None)

LABELS = {
    "positive": "🟢 Positif",
    "negative": "🔴 Négatif",
    "neutral": "🟡 Neutre",
}

def analyser(texte):
    if not texte or not texte.strip():
        raise gr.Error("Veuillez saisir un texte à analyser.")
    scores = classifier(texte, truncation=True, max_length=512)[0]
    return {LABELS[s["label"].lower()]: float(s["score"]) for s in scores}

theme = gr.themes.Soft(
    primary_hue="pink",
    secondary_hue="purple",
    neutral_hue="stone",
    font=[gr.themes.GoogleFont("Poppins"), "sans-serif"],
    radius_size="lg",
).set(
    button_primary_background_fill="#D4537E",
    button_primary_background_fill_hover="#B8436B",
    button_primary_text_color="white",
    block_border_color="#F4C0D1",
)

CSS = """
.gradio-container {
    max-width: 740px !important;
    margin: auto;
    background: #1c1c1c !important;
    color: #f5f5f5 !important;
}
body {background: #111111 !important;}
#entete {
    text-align: center; padding: 20px 12px; border-radius: 16px;
    background: linear-gradient(135deg, #F4C0D1, #CECBF6);
}
#entete h1 {color: #4B1528; font-size: 2rem; margin: 0 0 4px;}
#entete p {color: #72243E; margin: 0;}
.card {
    background: #1b1b1b !important;
    border: 1px solid #F4C0D1;
    border-radius: 16px;
    padding: 16px;
    min-height: 220px;
}
.output-card {border-color: #CECBF6;}
.card label, .card span {color: #f5f5f5 !important;}
textarea {
    background: #1b1b1b !important;
    color: #f5f5f5 !important;
    border: 1px solid #F4C0D1 !important;
    border-radius: 12px !important;
}
#clear-btn, #clear-btn button {
    background: #1b1b1b !important;
    color: #f5f5f5 !important;
    border: 1px solid #D4537E !important;
    border-radius: 10px !important;
}
#analyze-btn, #analyze-btn button {
    background: #D4537E !important;
    color: #ffffff !important;
    border: 1px solid #D4537E !important;
    border-radius: 10px !important;
}
#about-model {
    background: #1b1b1b !important;
    border: 1px solid #D4537E !important;
    border-radius: 12px !important;
    color: #f5f5f5 !important;
}
footer {display: none !important;}
"""

with gr.Blocks(title="Analyse de sentiments") as demo:
    gr.HTML(
        "<div id='entete'><h1>Analyse de sentiments</h1>"
        "<p>Classification d'un texte : positif, négatif ou neutre</p></div>"
    )

    with gr.Row(equal_height=True):
        with gr.Column(elem_classes=["card", "input-card"]):
            texte = gr.Textbox(
                label="Texte à analyser",
                placeholder="Écrivez ou collez votre texte ici...",
                lines=8, max_lines=12,
            )
            with gr.Row():
                btn_effacer = gr.ClearButton(value="Effacer", elem_id="clear-btn")
                btn_analyser = gr.Button(
                    "Analyser",
                    variant="primary",
                    elem_id="analyze-btn",
                )
        with gr.Column(elem_classes=["card", "output-card"]):
            resultat = gr.Label(label="Sentiment prédit", num_top_classes=3)

    gr.Examples(
        examples=[
            ["J'adore ce produit, la qualité est excellente !"],
            ["Le service était horrible, je ne reviendrai jamais."],
            ["Le colis arrive demain."],
            ["أحب هذا المنتج كثيرا"],
        ],
        inputs=texte,
        label="Exemples",
    )

    with gr.Accordion("À propos du modèle", open=False, elem_id="about-model"):
        gr.Markdown(
            f"**Modèle :** `{MODEL}` (Hugging Face)  \n"
            "**Langues :** français, anglais, arabe et autres  \n"
            "**Limites :** ironie et sarcasme mal détectés, textes très courts ambigus."
        )

    btn_effacer.add([texte, resultat])
    btn_analyser.click(analyser, inputs=texte, outputs=resultat)
    texte.submit(analyser, inputs=texte, outputs=resultat)

if __name__ == "__main__":
    demo.launch(theme=theme, css=CSS)