import streamlit as st
import requests
import pandas as pd
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #1e3a8a, #0891b2);
    color: white;
}

h1, h2, h3, p, label {
    color: white !important;
}

[data-testid="stMetric"] {
    background-color: rgba(255, 255, 255, 0.15);
    padding: 20px;
    border-radius: 15px;
    border: 1px solid rgba(255,255,255,0.3);
}

[data-testid="stDataFrame"] {
    background-color: white;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="Dashboard Phishing", layout="wide")

st.title(" Tableau de bord - Détection phishing")

GATEWAY_REPORTS = "http://127.0.0.1:5000/reports"

try:
    r = requests.get(GATEWAY_REPORTS, timeout=3)
    r.raise_for_status()
    data = r.json()

    if not data:
        st.warning("Aucun signalement trouvé.")
    else:
        df = pd.DataFrame(
            data,
            columns=["ID", "Expéditeur", "Objet", "Contenu", "Risque", "Score"]
        )

        st.metric("Nombre de signalements", len(df))

        col1, col2, col3 = st.columns(3)
        col1.metric("Risque élevé", len(df[df["Risque"] == "HIGH"]))
        col2.metric("Risque moyen", len(df[df["Risque"] == "MEDIUM"]))
        col3.metric("Risque faible", len(df[df["Risque"] == "LOW"]))

        st.subheader("Liste des signalements")
        st.dataframe(df, use_container_width=True)

        st.subheader("Répartition des risques")
        st.bar_chart(df["Risque"].value_counts())

except Exception:
    st.error("Impossible de contacter le Gateway. Vérifie que gateway.py est lancé.")