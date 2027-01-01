import streamlit as st

from services.snapshot_olap import (
    get_snapshot_dimension_members,
    get_snapshot_analysis_data,
)

from services.snapshot_hierarchies import (
    get_snapshot_hierarchy_level,
    get_snapshot_hierarchy_children,
    get_snapshot_hierarchy_parent,
)

from services.pivot_service import create_pivot_table


# ==================================================
# 1. Membres OLAP
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_dimension_members(dimension_key):

    return get_snapshot_dimension_members(
        dimension_key
    )


# ==================================================
# 2. Analyse multidimensionnelle
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_analysis_data(
    row_dimension,
    measure_keys,
    column_dimension=None,
    filters=None,
):

    return get_snapshot_analysis_data(
        row_dimension=row_dimension,
        measure_keys=measure_keys,
        column_dimension=column_dimension,
        filters=filters,
    )


# ==================================================
# 3. Analyse hierarchique
# ==================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_hierarchy_level(
    hierarchy_key,
    level_index,
    measure_keys,
):

    return get_snapshot_hierarchy_level(
        hierarchy_key,
        level_index,
        measure_keys,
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

    return get_snapshot_hierarchy_children(
        hierarchy_key,
        member_unique_name,
        measure_keys,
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

    return get_snapshot_hierarchy_parent(
        hierarchy_key,
        member_unique_name,
        measure_keys,
    )