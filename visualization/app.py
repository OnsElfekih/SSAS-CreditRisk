
import streamlit as st

from config.settings import (
    APP_NAME,
    SSAS_SERVER,
    SSAS_DATABASE,
    SSAS_CUBE,
)

from services.ssas_connection import test_connection
from services.data_loader import load_data


st.set_page_config(
    page_title=APP_NAME,
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Identité de l'application

st.sidebar.title("CreditRisk Analytics")

st.sidebar.caption(
    "Plateforme d'analyse du risque de crédit"
)

st.sidebar.divider()


# Définition des pages

overview = st.Page(
    "pages/overview.py",
    title="Vue d'ensemble",
    icon=":material/dashboard:",
    default=True,
)

risk_analysis = st.Page(
    "pages/risk_analysis.py",
    title="Analyse des risques",
    icon=":material/monitoring:",
)

olap_explorer = st.Page(
    "pages/olap_explorer.py",
    title="Explorateur OLAP",
    icon=":material/view_in_ar:",
)

model_evaluation = st.Page(
    "pages/model_evaluation.py",
    title="Évaluation du modèle",
    icon=":material/model_training:",
)

benchmark = st.Page(
    "pages/benchmark.py",
    title="Comparaison des performances",
    icon=":material/speed:",
)

about = st.Page(
    "pages/about.py",
    title="Architecture et à propos",
    icon=":material/account_tree:",
)


# Navigation

navigation = st.navigation(
    {
        "Analyse du crédit": [
            overview,
            risk_analysis,
            olap_explorer,
        ],
        "Expérimentations": [
            model_evaluation,
            benchmark,
        ],
        "Projet": [
            about,
        ],
    }
)


# Barre latérale commune

st.sidebar.divider()

st.sidebar.subheader("Source de données")

st.sidebar.write(
    "Mode : connexion directe à SSAS"
)

with st.sidebar.expander(
    "Détails de la connexion"
):
    st.write(f"Serveur : {SSAS_SERVER}")
    st.write(f"Base : {SSAS_DATABASE}")
    st.write(f"Cube : {SSAS_CUBE}")


if st.sidebar.button(
    "Actualiser les données",
    width="stretch",
    icon=":material/refresh:",
):
    load_data.clear()
    st.rerun()


try:
    connection_info = test_connection()

    st.sidebar.success("SSAS connecté")

    st.sidebar.caption(
        f"Version : {connection_info['version']}"
    )

except Exception:
    st.sidebar.error("SSAS indisponible")

    st.sidebar.caption(
        "Vérifiez le service SSAS local."
    )


st.sidebar.divider()

st.sidebar.caption(
    "Projet SSAS multidimensionnel"
)

st.sidebar.caption(
    "Ons ELFEKIH | Eya GUIZANI"
)

st.sidebar.markdown(
    "[Dépôt GitHub]"
    "(https://github.com/OnsElfekih/SSAS-CreditRisk)"
)


# Exécution de la page sélectionnée

navigation.run()
