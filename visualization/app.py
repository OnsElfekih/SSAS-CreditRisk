import streamlit as st

from config.settings import APP_NAME

from services.snapshot_service import (
    get_snapshot_metadata,
    load_snapshot_data,
    clear_snapshot_cache,
)


st.set_page_config(
    page_title=APP_NAME,
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# 1. Identite de l'application
# ==================================================

st.sidebar.title("CreditRisk Analytics")

st.sidebar.caption(
    "Plateforme d'analyse du risque de crédit"
)

st.sidebar.divider()


# ==================================================
# 2. Definition des pages
# ==================================================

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


# ==================================================
# 3. Navigation
# ==================================================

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


# ==================================================
# 4. Source des donnees
# ==================================================

st.sidebar.divider()

st.sidebar.subheader("Source de données")

st.sidebar.write(
    "SSAS multidimensionnel"
)

st.sidebar.caption(
    "Version publique — données exportées"
)

try:

    metadata = get_snapshot_metadata()

    snapshot = load_snapshot_data()

    st.sidebar.success(
        "Données disponibles"
    )

    with st.sidebar.expander(
        "Détails de la source"
    ):

        st.write(
            f"Base : {metadata['database']}"
        )

        st.write(
            f"Cube : {metadata['cube']}"
        )

        st.write(
            f"Nombre de crédits : {len(snapshot)}"
        )

        st.write(
            f"Modèle : version "
            f"{metadata['model_version']}"
        )

        st.write(
            "Extraction : MDX DRILLTHROUGH"
        )

        st.caption(
            f"Date d'export : "
            f"{metadata['exported_at'][:10]}"
        )

except Exception as error:

    st.sidebar.error(
        "Données indisponibles"
    )

    st.error(
        f"Impossible de charger les données : {error}"
    )

    st.stop()


# ==================================================
# 5. Rechargement des donnees
# ==================================================

if st.sidebar.button(
    "Recharger les données",
    width="stretch",
    icon=":material/refresh:",
):

    clear_snapshot_cache()

    st.cache_data.clear()

    st.rerun()


# ==================================================
# 6. Informations du projet
# ==================================================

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


# ==================================================
# 7. Execution de la page
# ==================================================

navigation.run()