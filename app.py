import streamlit as st
from openai import OpenAI
import base64
from PIL import Image
import io
import os
import json

# ---------- CONFIG ----------
st.set_page_config(
    page_title="Diagnostiqueur de Plantes 🌿",
    page_icon="🌿",
    layout="wide"
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ---------- UI ----------
st.title("🌿 Diagnostiqueur de Plantes")
st.markdown("Prends une photo ou upload une image de ta plante pour obtenir un diagnostic intelligent.")

ville = st.selectbox(
    "🌍 Localisation de la plante",
    ["Dakar", "Paris", "Marseille", "Autre"]
)

if ville == "Autre":
    ville = st.text_input("Entre ta ville")

# Choix du mode
mode = st.radio(
    "Choisis une option :",
    ["📷 Prendre une photo", "🖼️ Uploader une image"],
    horizontal=True
)

image_file = None

if mode == "📷 Prendre une photo":
    image_file = st.camera_input("Prends une photo de ta plante")

else:
    image_file = st.file_uploader("Upload une image", type=["jpg", "png", "jpeg"])

# ---------- TRAITEMENT ----------
if image_file is not None:

    image = Image.open(image_file)
    st.image(image, caption="Image envoyée", width="stretch")

    buffered = io.BytesIO()
    image.save(buffered, format="JPEG")
    img_base64 = base64.b64encode(buffered.getvalue()).decode()

    if st.button("🔍 Analyser la plante"):

        with st.spinner("Analyse en cours..."):

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"""
                                Identifie cette plante et donne des conseils d'entretien adaptés à la ville suivante : {ville}.
                                
                                Les conseils doivent prendre en compte :
                                - le climat probable
                                - la chaleur
                                - l'humidité
                                - l'exposition au soleil
                                
                                Donne des conseils simples sur :
                                - Arrosage
                                - Lumière
                                - Type de sol
                                - Fréquence d'entretien
                                
                                Réponds en français de manière claire et structurée.
                                """
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ]
            )

            st.success("Analyse terminée !")
            st.markdown("### 🧠 Diagnostic")
            st.write(response.choices[0].message.content)
            # ----- BOUTON SCORE SANTE -----
if st.button("📊 Voir le score de santé de la plante"):

    with st.spinner("Évaluation de la santé en cours..."):

        score_response = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"""
                            Analyse l'état de santé de cette plante située à {ville}.

                            Donne :
                            - Un score de santé sur 100
                            - Si le score est inférieur à 80, donne un conseil court pour améliorer la santé.

                            Réponds STRICTEMENT en JSON :

                            {{
                                "score_sante": 0
                            }}
                            """
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{img_base64}"
                            }
                        }
                    ]
                }
            ]
        )

        try:
            score_data = json.loads(score_response.choices[0].message.content)
            score = int(score_data["score_sante"])
            conseil = score_data["conseil"]
            st.markdown("## 📊 Score de santé")

            if score >= 80:
                st.success(f"🌱 {score}/100 - Plante en bonne santé")
            elif score >= 50:
                st.warning(f"🟡 {score}/100 - Santé moyenne")
            else:
                st.error(f"🔴 {score}/100 - Plante en difficulté")

            st.progress(score)
            #  Si score < 80 on affiche le conseil
            if score < 80 and conseil:
                st.markdown("### 💡 Conseil pour améliorer la santé")
                st.info(conseil)

        except:
            st.error("Impossible d'évaluer le score.")
        