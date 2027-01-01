
import pandas as pd
import streamlit as st

from config.olap_catalog import DIMENSIONS

from queries.model_evaluation import (
    EVALUATION_MEASURES,
    MODEL_EVALUATION_QUERY,
    DATASET_SPLIT_QUERY,
    build_segment_evaluation_query,
)

from services.ssas_connection import execute_mdx


# ==================================================
# 1. Normalisation des mesures
# ==================================================

COLUMN_MAPPING = {
    mdx_name: key
    for key, mdx_name in EVALUATION_MEASURES.items()
}


def prepare_evaluation_data(df):

    result = df.rename(
        columns=COLUMN_MAPPING
    ).copy()

    for key in EVALUATION_MEASURES:

        if key in result.columns:

            result[key] = pd.to_numeric(
                result[key],
                errors="raise",
            )

    return result


# ==================================================
# 2. Évaluation globale
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_model_evaluation():

    df = execute_mdx(
        MODEL_EVALUATION_QUERY
    )

    return prepare_evaluation_data(df)


# ==================================================
# 3. Répartition Train / Test
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_dataset_split():

    df = execute_mdx(
        DATASET_SPLIT_QUERY
    )

    caption_column = (
        "[Dim_Prediction].[Dataset Split]"
        ".[Dataset Split].[MEMBER_CAPTION]"
    )

    df = prepare_evaluation_data(df)

    return df.rename(
        columns={
            caption_column: "dataset_split"
        }
    )


# ==================================================
# 4. Évaluation par segment
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_segment_evaluation(dimension_key):

    query = build_segment_evaluation_query(
        dimension_key
    )

    df = execute_mdx(query)

    result = prepare_evaluation_data(df)

    caption_column = (
        DIMENSIONS[dimension_key]["level"]
        + ".[MEMBER_CAPTION]"
    )

    return result.rename(
        columns={
            caption_column: "segment"
        }
    )
