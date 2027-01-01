import streamlit as st

from config.olap_catalog import DIMENSIONS

from queries.model_evaluation import (
    EVALUATION_MEASURES,
)

from services.snapshot_service import (
    load_snapshot_data,
    filter_snapshot,
    aggregate_snapshot,
)

from services.snapshot_olap import (
    sort_snapshot_segments,
)


MODEL_VERSION = 12

MEASURE_KEYS = list(
    EVALUATION_MEASURES.keys()
)


# ==================================================
# 1. Donnees du modele
# ==================================================

def get_model_data(test_only=False):

    filters = {
        "model_version": [MODEL_VERSION]
    }

    if test_only:

        filters["dataset_split"] = ["test"]

    return filter_snapshot(
        load_snapshot_data(),
        filters,
    )


# ==================================================
# 2. Evaluation globale
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_model_evaluation():

    df = get_model_data(test_only=True)

    return aggregate_snapshot(
        df,
        measure_keys=MEASURE_KEYS,
    )


# ==================================================
# 3. Repartition Train / Test
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_dataset_split():

    df = get_model_data()

    result = aggregate_snapshot(
        df,
        group_columns=["dataset_split"],
        measure_keys=["credit_count"],
    )

    return sort_snapshot_segments(
        result,
        ["dataset_split"],
    )


# ==================================================
# 4. Evaluation par segment
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_segment_evaluation(dimension_key):

    if dimension_key not in DIMENSIONS:

        raise ValueError("Attribut inconnu.")

    dimension = DIMENSIONS[dimension_key]

    if dimension["dimension"] == "Dim_Prediction":

        raise ValueError(
            "Selectionnez un attribut client, "
            "credit ou profil financier."
        )

    df = get_model_data(test_only=True)

    result = aggregate_snapshot(
        df,
        group_columns=[dimension_key],
        measure_keys=MEASURE_KEYS,
    )

    result[dimension_key] = (
        result[dimension_key].astype(str)
    )

    result = sort_snapshot_segments(
        result,
        [dimension_key],
    )

    return result.rename(columns={
        dimension_key: "segment"
    })