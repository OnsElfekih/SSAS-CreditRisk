
import streamlit as st
import plotly.express as px

from config.olap_catalog import (
    HIERARCHIES,
    MEASURES,
    MEASURE_GROUPS,
)

from services.olap_service import (
    get_hierarchy_level,
    get_hierarchy_children,
    get_hierarchy_parent,
)

from services.olap_display import format_measure
from services.charts import style_chart


DEFAULT_MEASURES = [
    "credit_count",
    "actual_rate",
    "predicted_rate",
]


# ==================================================
# 1. Initialisation de la navigation
# ==================================================

def reset_navigation():

    st.session_state["hierarchy_path"] = []


def initialize_navigation():

    if "hierarchy_path" not in st.session_state:

        reset_navigation()


# ==================================================
# 2. Drill-down et Roll-up
# ==================================================

def drill_down(member_unique_name, member_caption):

    st.session_state["hierarchy_path"].append({
        "unique_name": member_unique_name,
        "caption": member_caption,
    })


def roll_up():

    if st.session_state["hierarchy_path"]:

        st.session_state["hierarchy_path"].pop()


# ==================================================
# 3. Tableau hiérarchique
# ==================================================

def prepare_hierarchy_table(df, measure_keys):

    result = df[
        ["member_caption"] + measure_keys
    ].copy()

    labels = {
        "member_caption": "Segment",
    }

    for key in measure_keys:

        result[key] = result[key].map(
            lambda value: format_measure(value, key)
        )

        labels[key] = MEASURES[key]["label"]

    return result.rename(columns=labels)


# ==================================================
# 4. Graphique hiérarchique
# ==================================================

def create_hierarchy_chart(df, measure_key):

    result = df.copy()

    result["display_value"] = result[
        measure_key
    ].map(
        lambda value: format_measure(
            value, measure_key
        )
    )

    value_format = MEASURES[
        measure_key
    ]["format"]

    if value_format == "percent":

        result[measure_key] *= 100

    fig = px.bar(
        result,
        x="member_caption",
        y=measure_key,
        text="display_value",
        custom_data=["display_value"],
        labels={
            "member_caption": "Segment",
            measure_key:
                MEASURES[measure_key]["label"],
        },
        title=MEASURES[measure_key]["label"],
    )

    fig.update_traces(
        marker_color="#3B82F6",
        textposition="auto",
        hovertemplate=(
            "%{x}<br>"
            "%{customdata[0]}"
            "<extra></extra>"
        ),
    )

    fig.update_xaxes(type="category")

    if value_format == "percent":

        fig.update_yaxes(
            ticksuffix=" %",
            range=[0, 100],
        )

    elif value_format == "amount":

        fig.update_yaxes(ticksuffix=" DM")

    elif value_format == "duration":

        fig.update_yaxes(ticksuffix=" mois")

    return style_chart(fig, height=430)


# ==================================================
# 5. Interface principale
# ==================================================

def render_hierarchy_analysis():

    initialize_navigation()

    with st.container(border=True):

        st.subheader(
            "Configuration de la navigation"
        )

        hierarchy_key = st.selectbox(
            "Hiérarchie à explorer",
            options=list(HIERARCHIES.keys()),
            format_func=lambda key:
                HIERARCHIES[key]["label"],
            key="selected_hierarchy",
            on_change=reset_navigation,
        )

        hierarchy = HIERARCHIES[hierarchy_key]

        measure_keys = st.multiselect(
            "Mesures à analyser",
            options=list(
                MEASURE_GROUPS["Analyse du crédit"]
            ),
            default=DEFAULT_MEASURES,
            format_func=lambda key:
                MEASURES[key]["label"],
            key="hierarchy_measures",
            placeholder="Sélectionner les mesures",
        )

        if not measure_keys:

            st.warning(
                "Sélectionnez au moins une mesure."
            )

            return

    # ==============================================
    # 6. Chargement du niveau courant
    # ==============================================

    path = st.session_state["hierarchy_path"]

    current_level = len(path)

    max_level = len(hierarchy["levels"]) - 1

    with st.spinner(
        "Analyse des données..."
    ):

        if not path:

            df = get_hierarchy_level(
                hierarchy_key,
                0,
                measure_keys,
            )

        else:

            df = get_hierarchy_children(
                hierarchy_key,
                path[-1]["unique_name"],
                measure_keys,
            )

    if df.empty:

        st.warning(
            "Aucune donnée disponible à ce niveau."
        )

        st.button(
            "Remonter au niveau supérieur",
            on_click=roll_up,
        )

        return

    # ==============================================
    # 7. Navigation
    # ==============================================

    with st.container(border=True):

        st.subheader("Navigation hiérarchique")

        current_label = hierarchy[
            "levels"
        ][current_level]["label"]

        breadcrumb = [
            hierarchy["levels"][0]["label"]
        ]

        breadcrumb.extend(
            item["caption"]
            for item in path[1:]
        )

        st.caption(
            " / ".join(breadcrumb)
        )

        st.write(
            f"**Niveau actuel :** {current_label}"
        )

        st.progress(
            current_level / max_level,
            text=(
                f"Niveau {current_level + 1} "
                f"sur {max_level + 1}"
            ),
        )

        members = dict(zip(
            df["member_unique_name"],
            df["member_caption"],
        ))

        selected_member = st.selectbox(
            "Segment à explorer",
            options=list(members.keys()),
            format_func=lambda key:
                members[key],
            key=(
                f"hierarchy_member_"
                f"{hierarchy_key}_{current_level}"
            ),
        )

        col1, col2, col3 = st.columns(3)

        col1.button(
            "Drill-down — Détailler",
            icon=":material/arrow_downward:",
            disabled=current_level >= max_level,
            width="stretch",
            on_click=drill_down,
            args=(
                selected_member,
                members[selected_member],
            ),
        )

        col2.button(
            "Roll-up — Remonter",
            icon=":material/arrow_upward:",
            disabled=current_level == 0,
            width="stretch",
            on_click=roll_up,
        )

        col3.button(
            "Revenir à la racine",
            icon=":material/home:",
            disabled=current_level == 0,
            width="stretch",
            on_click=reset_navigation,
        )

    # ==============================================
    # 8. Résultats
    # ==============================================

    st.subheader("Résultats de la navigation")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Niveau actuel",
        current_level + 1,
        border=True,
    )

    col2.metric(
        "Segments analysés",
        len(df),
        border=True,
    )

    col3.metric(
        "Mesures sélectionnées",
        len(measure_keys),
        border=True,
    )

    with st.container(border=True):

        st.subheader("Tableau hiérarchique")

        display = prepare_hierarchy_table(
            df,
            measure_keys,
        )

        st.dataframe(
            display,
            hide_index=True,
            width="stretch",
        )

    with st.container(border=True):

        st.subheader(
            "Visualisation des résultats"
        )

        chart_measure = st.selectbox(
            "Mesure à visualiser",
            options=measure_keys,
            format_func=lambda key:
                MEASURES[key]["label"],
            key="hierarchy_chart_measure",
        )

        fig = create_hierarchy_chart(
            df,
            chart_measure,
        )

        st.plotly_chart(
            fig,
            width="stretch",
        )

    st.caption(
        "Les agrégations et les mesures de chaque "
        "niveau sont calculées à partir des données exportées de SSAS."
    )
