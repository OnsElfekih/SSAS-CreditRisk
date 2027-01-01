
import streamlit as st

from services.data_loader import load_data
from services.charts import risk_donut

from services.formatting import (
    format_number,
    format_percent,
    format_amount,
)

from queries.overview import GLOBAL_KPI_QUERY


st.title("Vue d'ensemble")

st.caption(
    "Indicateurs globaux du portefeuille de crédits"
)

st.divider()


# Chargement des données

try:
    with st.spinner(
        "Chargement des données du portefeuille..."
    ):
        df = load_data(GLOBAL_KPI_QUERY)

except Exception as error:
    st.error(
        f"Impossible de charger les données : {error}"
    )
    st.stop()

if df.empty:
    st.warning(
        "Aucune donnée disponible."
    )
    st.stop()


row = df.iloc[0]

count = int(row["credit_count"])
amount = int(row["credit_amount"])
actual = int(row["actual_risk"])
predicted = int(row["predicted_risk"])


# Indicateurs clés

st.subheader("Indicateurs clés")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Nombre total de crédits",
    format_number(count),
    border=True,
)

c2.metric(
    "Montant total des crédits",
    format_amount(amount, 0),
    border=True,
)

c3.metric(
    "Taux de risque réel",
    format_percent(row["actual_rate"]),
    border=True,
)

c4.metric(
    "Taux de risque prédit",
    format_percent(row["predicted_rate"]),
    border=True,
)

c5, c6, c7 = st.columns(3)

c5.metric(
    "Montant moyen",
    format_amount(row["average_amount"]),
    border=True,
)

c6.metric(
    "Durée moyenne",
    f"{format_number(row['average_duration'], 1)} mois",
    border=True,
)

c7.metric(
    "Probabilité moyenne de risque",
    format_percent(row["average_probability"]),
    border=True,
)

st.divider()


# Répartition du risque

st.subheader("Répartition du risque de crédit")

left, right = st.columns(2)

with left:
    with st.container(border=True):
        st.plotly_chart(
            risk_donut(
                count,
                actual,
                "Risque réel",
            ),
            width="stretch",
        )

with right:
    with st.container(border=True):
        st.plotly_chart(
            risk_donut(
                count,
                predicted,
                "Risque prédit",
            ),
            width="stretch",
        )


st.caption(
    "Les distributions du risque réel et prédit "
    "portent sur l'ensemble des données, incluant "
    "les observations d'entraînement et de test."
)

st.caption(
    "Source : données extraites du cube multidimensionnel SSAS — "
    "CreditRisk_Cube"
)
