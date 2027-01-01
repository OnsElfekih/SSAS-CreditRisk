
import streamlit as st
from services.hierarchy_ui import render_hierarchy_analysis
from config.olap_catalog import (
    DIMENSIONS,
    MEASURES,
    MEASURE_GROUPS,
)

from config.translations import translate_member

from services.olap_service import (
    get_dimension_members,
    get_analysis_data,
    create_pivot_table,
)

from services.olap_display import (
    prepare_display_table,
    prepare_display_pivot,
    create_analysis_chart,
)


# ==================================================
# 1. Configuration de la page
# ==================================================

st.title("Explorateur OLAP")

st.caption(
    "Explorez le risque de crédit à travers "
    "les dimensions et les mesures du cube SSAS."
)

st.divider()


DEFAULT_MEASURES = [
    "credit_count",
    "actual_rate",
    "predicted_rate",
]


# ==================================================
# 2. Fonctions utilitaires
# ==================================================

def dimension_label(key):

    if key is None:
        return "Aucun"

    return DIMENSIONS[key]["label"]


def measure_label(key):

    return MEASURES[key]["label"]


def swap_axes():

    row = st.session_state["olap_row"]
    column = st.session_state["olap_column"]

    if column is not None:

        st.session_state["olap_row"] = column
        st.session_state["olap_column"] = row


# ==================================================
# 3. Initialisation de l'état
# ==================================================

if "olap_row" not in st.session_state:

    st.session_state["olap_row"] = "age"


if "olap_column" not in st.session_state:

    st.session_state["olap_column"] = "duration"


# ==================================================
# 4. Module d'analyse libre
# ==================================================

def render_free_analysis():

    with st.container(border=True):

        st.subheader("Configuration de l'analyse")

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:

            row_dimension = st.selectbox(
                "Attribut en lignes",
                options=list(DIMENSIONS.keys()),
                format_func=dimension_label,
                key="olap_row",
            )

        column_options = [None] + [
            key
            for key in DIMENSIONS
            if key != row_dimension
        ]

        if (
            st.session_state["olap_column"]
            not in column_options
        ):

            st.session_state["olap_column"] = None

        with col2:

            column_dimension = st.selectbox(
                "Attribut en colonnes",
                options=column_options,
                format_func=dimension_label,
                key="olap_column",
            )

        with col3:

            st.write("Orientation")

            st.button(
                "Inverser les axes",
                icon=":material/swap_horiz:",
                width="stretch",
                disabled=column_dimension is None,
                on_click=swap_axes,
            )

        measure_keys = st.multiselect(
            "Mesures à analyser",
            options=list(MEASURES.keys()),
            default=DEFAULT_MEASURES,
            format_func=measure_label,
            key="olap_measures",
        )

        st.divider()

        st.subheader("Filtres")

        filter_dimensions = st.multiselect(
            "Attributs à filtrer",
            options=list(DIMENSIONS.keys()),
            format_func=dimension_label,
            key="olap_filter_dimensions",
        )

        filters = {}

        filter_columns = st.columns(2)

        for index, dimension_key in enumerate(
            filter_dimensions
        ):

            members = get_dimension_members(
                dimension_key
            )

            with filter_columns[index % 2]:

                selected_members = st.multiselect(
                    dimension_label(dimension_key),
                    options=list(members.keys()),
                    default=list(members.keys()),
                    format_func=lambda value, key=dimension_key:
                        translate_member(key, value),
                    key=f"olap_filter_{dimension_key}",
                )

            filters[dimension_key] = [
                members[caption]
                for caption in selected_members
            ]

        # Éviter les sélections vides

        if not measure_keys:

            st.warning(
                "Sélectionnez au moins une mesure."
            )

            return

        if any(
            not members
            for members in filters.values()
        ):

            st.warning(
                "Sélectionnez au moins un membre "
                "pour chaque filtre."
            )

            return

        # Avertissement pour les mesures ML

        model_measures = set(
            MEASURE_GROUPS["Évaluation du modèle"]
        )

        if model_measures.intersection(measure_keys):

            test_member = (
                "[Dim_Prediction]."
                "[Dataset Split].&[test]"
            )

            if filters.get("dataset_split") != [
                test_member
            ]:

                st.info(
                    "Pour évaluer la généralisation "
                    "du modèle, sélectionnez uniquement "
                    "la partition Test."
                )

    # ==============================================
    # 5. Exécution de l'analyse
    # ==============================================

    with st.spinner(
        "Analyse des données..."
    ):

        df = get_analysis_data(
            row_dimension=row_dimension,
            column_dimension=column_dimension,
            measure_keys=measure_keys,
            filters=filters,
        )

    if df.empty:

        st.warning(
            "Aucune donnée ne correspond "
            "aux critères sélectionnés."
        )

        return

    st.divider()

    # ==============================================
    # 6. Résumé de l'analyse
    # ==============================================

    st.subheader("Résultats de l'analyse")

    summary_columns = st.columns(3)

    summary_columns[0].metric(
        "Segments analysés",
        len(df),
        border=True,
    )

    summary_columns[1].metric(
        "Mesures sélectionnées",
        len(measure_keys),
        border=True,
    )

    summary_columns[2].metric(
        "Attributs filtrés",
        len(filters),
        border=True,
    )

    # ==============================================
    # 7. Tableaux analytiques
    # ==============================================

    with st.container(border=True):

        st.subheader("Tableau analytique")

        display = prepare_display_table(
            df,
            [
                row_dimension,
                column_dimension,
            ],
            measure_keys,
        )

        st.dataframe(
            display,
            hide_index=True,
            width="stretch",
        )

    # ==============================================
    # 8. Tableau croisé
    # ==============================================

    if column_dimension is not None:

        with st.container(border=True):

            st.subheader("Tableau croisé")

            pivot_measure = st.selectbox(
                "Mesure du tableau croisé",
                options=measure_keys,
                format_func=measure_label,
                key="olap_pivot_measure",
            )

            pivot = create_pivot_table(
                df,
                row_dimension,
                column_dimension,
                pivot_measure,
            )

            display_pivot = prepare_display_pivot(
                pivot,
                row_dimension,
                column_dimension,
                pivot_measure,
            )

            st.dataframe(
                display_pivot,
                width="stretch",
            )

            st.caption(
                "L'inversion des axes génère une "
                "nouvelle configuration de la "
                "requête multidimensionnelle."
            )

    # ==============================================
    # 9. Visualisation graphique
    # ==============================================

    with st.container(border=True):

        st.subheader("Visualisation des résultats")

        chart_measure = st.selectbox(
            "Mesure à visualiser",
            options=measure_keys,
            format_func=measure_label,
            key="olap_chart_measure",
        )

        fig = create_analysis_chart(
            df,
            row_dimension,
            chart_measure,
            column_dimension,
        )

        st.plotly_chart(
            fig,
            width="stretch",
        )

    st.caption(
        "Les taux et les moyennes sont calculés "
        "à partir des données exportées de SSAS. Les segments de "
        "faible effectif doivent être interprétés "
        "avec prudence."
    )


# ==================================================
# 10. Navigation entre les modules
# ==================================================

mode = st.radio(
    "Mode d'exploration",
    options=[
        "Analyse libre",
        "Navigation hiérarchique",
    ],
    horizontal=True,
    label_visibility="collapsed",
)

try:

    if mode == "Analyse libre":

        render_free_analysis()

    else:

        render_hierarchy_analysis()


except Exception as error:

    st.error(
        "Impossible d'exécuter l'analyse OLAP."
    )

    st.caption(str(error))


st.divider()

st.caption(
    "Source : données extraites du cube multidimensionnel SSAS "
    "— CreditRisk_Cube"
)
