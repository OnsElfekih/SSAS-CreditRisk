
import streamlit as st

from services.data_loader import load_data

from services.data_processing import (
    AGE_ORDER,
    DURATION_ORDER,
)

from services.formatting import (
    format_number,
    format_percent,
)

from services.charts import (
    risk_comparison,
    purpose_chart,
    risk_heatmap,
)

from queries.overview import (
    RISK_BY_AGE_QUERY,
    RISK_BY_DURATION_QUERY,
    RISK_BY_PURPOSE_QUERY,
    RISK_HEATMAP_QUERY,
)


st.title("Analyse des risques")

st.caption(
    "Analyse multidimensionnelle du risque "
    "de crédit par segment"
)

st.divider()


# Chargement des données

try:
    with st.spinner(
        "Chargement des données par segment..."
    ):
        age_df = load_data(
            RISK_BY_AGE_QUERY
        )

        duration_df = load_data(
            RISK_BY_DURATION_QUERY
        )

        purpose_df = load_data(
            RISK_BY_PURPOSE_QUERY
        )

        heatmap_df = load_data(
            RISK_HEATMAP_QUERY
        )

except Exception as error:
    st.error(
        f"Impossible de charger les données : {error}"
    )
    st.stop()


if any(
    df.empty for df in [
        age_df,
        duration_df,
        purpose_df,
        heatmap_df,
    ]
):
    st.warning(
        "Certaines données par segment sont manquantes."
    )
    st.stop()


# Analyse par segment

st.subheader("Comparaison des segments")

left, right = st.columns(2)

with left:
    with st.container(border=True):
        st.plotly_chart(
            risk_comparison(
                age_df,
                "age_band",
                "Risque par tranche d'âge",
                AGE_ORDER,
            ),
            width="stretch",
        )

with right:
    with st.container(border=True):
        st.plotly_chart(
            risk_comparison(
                duration_df,
                "duration_group",
                "Risque par durée du crédit",
                DURATION_ORDER,
            ),
            width="stretch",
        )


left, right = st.columns(2)

with left:
    with st.container(border=True):
        st.plotly_chart(
            purpose_chart(purpose_df),
            width="stretch",
        )

with right:
    with st.container(border=True):
        st.plotly_chart(
            risk_heatmap(heatmap_df),
            width="stretch",
        )

st.divider()


# Observations métier dynamiques

st.subheader("Principales observations")

highest_age = age_df.loc[
    age_df["actual_rate"].idxmax()
]

highest_duration = duration_df.loc[
    duration_df["actual_rate"].idxmax()
]

highest_segment = heatmap_df.loc[
    heatmap_df["actual_rate"].idxmax()
]


c1, c2, c3 = st.columns(3)

with c1:
    with st.container(border=True):

        st.caption(
            "Tranche d'âge la plus à risque"
        )

        st.metric(
            str(highest_age["age_band"]),
            format_percent(
                highest_age["actual_rate"]
            ),
        )

        st.caption(
            f"{format_number(highest_age['credit_count'])} "
            "crédits"
        )


with c2:
    with st.container(border=True):

        st.caption(
            "Durée la plus à risque"
        )

        st.metric(
            str(highest_duration["duration_group"]),
            format_percent(
                highest_duration["actual_rate"]
            ),
        )

        st.caption(
            f"{format_number(highest_duration['credit_count'])} "
            "crédits"
        )


with c3:
    with st.container(border=True):

        st.caption(
            "Segment combiné le plus à risque"
        )

        st.metric(
            f"{highest_segment['age_band']} / "
            f"{highest_segment['duration_group']}",
            format_percent(
                highest_segment["actual_rate"]
            ),
        )

        st.caption(
            f"{format_number(highest_segment['credit_count'])} "
            "crédits"
        )


st.caption(
    "Ces résultats sont descriptifs. Les segments "
    "contenant peu de crédits doivent être "
    "interprétés avec prudence."
)

st.caption(
    "Source : données extraites du cube multidimensionnel SSAS — "
    "CreditRisk_Cube"
)
