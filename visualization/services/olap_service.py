
import pandas as pd
import streamlit as st

from config.olap_catalog import (
    DIMENSIONS,
    MEASURES,
    HIERARCHIES,
)

from queries.olap import (
    build_members_query,
    build_analysis_query,
)

from queries.hierarchies import (
    build_hierarchy_query,
    build_children_query,
    build_parent_query,
)

from services.ssas_connection import execute_mdx


# ==================================================
# 1. Récupération des membres des attributs
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_dimension_members(dimension_key):

    df = execute_mdx(
        build_members_query(dimension_key)
    )

    caption_column = next(
        col for col in df.columns
        if col.endswith("[MEMBER_CAPTION]")
    )

    unique_name_column = next(
        col for col in df.columns
        if col.endswith("[MEMBER_UNIQUE_NAME]")
    )

    return {
        str(row[caption_column]):
        str(row[unique_name_column])
        for _, row in df.iterrows()
    }


# ==================================================
# 2. Traitement des résultats hiérarchiques
# ==================================================

def prepare_hierarchy_data(df, hierarchy_key):

    hierarchy = HIERARCHIES[hierarchy_key]

    result = pd.DataFrame(index=df.index)

    caption_columns = [
        col for col in df.columns
        if col.endswith("[MEMBER_CAPTION]")
    ]

    unique_name_columns = [
        col for col in df.columns
        if col.endswith("[MEMBER_UNIQUE_NAME]")
    ]

    selected_level = None

    for level in reversed(hierarchy["levels"]):

        caption_column = (
            level["mdx"] + ".[MEMBER_CAPTION]"
        )

        unique_name_column = (
            level["mdx"] + ".[MEMBER_UNIQUE_NAME]"
        )

        if (
            caption_column in caption_columns
            and unique_name_column in unique_name_columns
        ):

            selected_level = level

            result["member_caption"] = (
                df[caption_column]
            )

            result["member_unique_name"] = (
                df[unique_name_column]
            )

            break

    # Traitement du membre racine

    if selected_level is None:

        if (
            not caption_columns
            and not unique_name_columns
            and len(df) == 1
        ):

            result["member_caption"] = (
                hierarchy["levels"][0]["label"]
            )

            result["member_unique_name"] = (
                hierarchy["mdx"] + ".DefaultMember"
            )

        elif df.empty:

            result["member_caption"] = pd.Series(
                dtype="object"
            )

            result["member_unique_name"] = pd.Series(
                dtype="object"
            )

        else:

            raise ValueError(
                "Impossible d'identifier le niveau "
                f"hiérarchique : {df.columns.tolist()}"
            )

    # Récupération des mesures

    for key, measure in MEASURES.items():

        if measure["mdx"] in df.columns:

            result[key] = pd.to_numeric(
                df[measure["mdx"]],
                errors="raise",
            )

    return result


# ==================================================
# 3. Analyse d'un niveau hiérarchique
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_hierarchy_level(
    hierarchy_key,
    level_index,
    measure_keys,
):

    query = build_hierarchy_query(
        hierarchy_key,
        level_index,
        measure_keys,
    )

    df = execute_mdx(query)

    return prepare_hierarchy_data(
        df,
        hierarchy_key,
    )


# ==================================================
# 4. Drill-down
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_hierarchy_children(
    hierarchy_key,
    member_unique_name,
    measure_keys,
):

    query = build_children_query(
        hierarchy_key,
        member_unique_name,
        measure_keys,
    )

    df = execute_mdx(query)

    return prepare_hierarchy_data(
        df,
        hierarchy_key,
    )


# ==================================================
# 5. Roll-up
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_hierarchy_parent(
    hierarchy_key,
    member_unique_name,
    measure_keys,
):

    query = build_parent_query(
        hierarchy_key,
        member_unique_name,
        measure_keys,
    )

    df = execute_mdx(query)

    return prepare_hierarchy_data(
        df,
        hierarchy_key,
    )


# ==================================================
# 6. Analyse multidimensionnelle : Slice et Dice
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_analysis_data(
    row_dimension,
    measure_keys,
    column_dimension=None,
    filters=None,
):

    query = build_analysis_query(
        row_dimension=row_dimension,
        measure_keys=measure_keys,
        column_dimension=column_dimension,
        filters=filters,
    )

    df = execute_mdx(query)

    result = pd.DataFrame(index=df.index)

    # Attribut placé en lignes

    row_column = (
        DIMENSIONS[row_dimension]["level"]
        + ".[MEMBER_CAPTION]"
    )

    result[row_dimension] = df[row_column]

    # Attribut placé en colonnes

    if column_dimension is not None:

        column_name = (
            DIMENSIONS[column_dimension]["level"]
            + ".[MEMBER_CAPTION]"
        )

        result[column_dimension] = df[column_name]

    # Mesures calculées par SSAS

    for key in measure_keys:

        mdx_name = MEASURES[key]["mdx"]

        result[key] = pd.to_numeric(
            df[mdx_name],
            errors="raise",
        )

    return result


# ==================================================
# 7. Pivot
# ==================================================

def create_pivot_table(
    df,
    row_dimension,
    column_dimension,
    measure_key,
):

    if row_dimension == column_dimension:

        raise ValueError(
            "Les deux axes doivent être différents."
        )

    required_columns = [
        row_dimension,
        column_dimension,
        measure_key,
    ]

    for column in required_columns:

        if column not in df.columns:

            raise ValueError(
                f"Colonne manquante : {column}"
            )

    if df.duplicated(
        subset=[row_dimension, column_dimension]
    ).any():

        raise ValueError(
            "Plusieurs valeurs existent pour "
            "un même segment."
        )

    row_order = (
        df[row_dimension]
        .drop_duplicates()
        .tolist()
    )

    column_order = (
        df[column_dimension]
        .drop_duplicates()
        .tolist()
    )

    pivot = df.pivot(
        index=row_dimension,
        columns=column_dimension,
        values=measure_key,
    )

    return pivot.reindex(
        index=row_order,
        columns=column_order,
    )
