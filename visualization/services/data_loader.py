import streamlit as st

from queries.overview import (
    GLOBAL_KPI_QUERY,
    RISK_BY_AGE_QUERY,
    RISK_BY_DURATION_QUERY,
    RISK_BY_PURPOSE_QUERY,
    RISK_HEATMAP_QUERY,
)

from services.snapshot_service import (
    load_snapshot_data,
    aggregate_snapshot,
)

from services.snapshot_olap import (
    get_snapshot_analysis_data,
)


GLOBAL_MEASURES = [
    "credit_count",
    "credit_amount",
    "actual_risk",
    "predicted_risk",
    "average_amount",
    "average_duration",
    "actual_rate",
    "predicted_rate",
    "average_probability",
]

RISK_MEASURES = [
    "credit_count",
    "actual_risk",
    "predicted_risk",
    "actual_rate",
    "predicted_rate",
]


@st.cache_data(ttl=300, show_spinner=False)
def load_data(query):

    # Indicateurs globaux

    if query == GLOBAL_KPI_QUERY:

        return aggregate_snapshot(
            load_snapshot_data(),
            measure_keys=GLOBAL_MEASURES,
        )

    # Analyse par age

    if query == RISK_BY_AGE_QUERY:

        return get_snapshot_analysis_data(
            row_dimension="age",
            measure_keys=RISK_MEASURES,
        ).rename(columns={
            "age": "age_band"
        })

    # Analyse par duree

    if query == RISK_BY_DURATION_QUERY:

        return get_snapshot_analysis_data(
            row_dimension="duration",
            measure_keys=RISK_MEASURES,
        ).rename(columns={
            "duration": "duration_group"
        })

    # Analyse par objet du credit

    if query == RISK_BY_PURPOSE_QUERY:

        return get_snapshot_analysis_data(
            row_dimension="purpose",
            measure_keys=[
                "credit_count",
                "credit_amount",
                "actual_risk",
                "actual_rate",
            ],
        ).rename(columns={
            "purpose": "purpose_category"
        })

    # Analyse croisee age et duree

    if query == RISK_HEATMAP_QUERY:

        return get_snapshot_analysis_data(
            row_dimension="age",
            column_dimension="duration",
            measure_keys=[
                "credit_count",
                "actual_risk",
                "actual_rate",
            ],
        ).rename(columns={
            "age": "age_band",
            "duration": "duration_group",
        })

    raise ValueError(
        "Requete non prise en charge "
        "par le mode Snapshot."
    )