
from config.settings import SSAS_CUBE

from config.olap_catalog import (
    DIMENSIONS,
    MEASURES,
)


def build_members_query(dimension_key):
    """Récupérer les membres d'un attribut OLAP."""

    dimension = DIMENSIONS[dimension_key]

    return f"""
SELECT
    {{
        [Measures].[Credit Count]
    }} ON COLUMNS,

    NON EMPTY
        {dimension['level']}.Members
        DIMENSION PROPERTIES
            MEMBER_CAPTION,
            MEMBER_UNIQUE_NAME
    ON ROWS

FROM [{SSAS_CUBE}]
"""


def build_dimension_set(dimension_key, filters):
    """Construire un ensemble de membres MDX."""

    dimension = DIMENSIONS[dimension_key]

    if dimension_key not in filters:
        return f"{dimension['level']}.Members"

    members = filters[dimension_key]

    if not members:
        raise ValueError(
            "Au moins un membre doit être sélectionné."
        )

    prefix = dimension["hierarchy"] + ".&["

    for member in members:
        if not member.startswith(prefix):
            raise ValueError(
                "Identifiant de membre incompatible."
            )

    return "{" + ", ".join(members) + "}"


def build_analysis_query(
    row_dimension,
    measure_keys,
    column_dimension=None,
    filters=None,
):
    """Construire une requête OLAP dynamique."""

    filters = filters or {}

    if row_dimension not in DIMENSIONS:
        raise ValueError("Dimension inconnue.")

    if (
        column_dimension is not None
        and column_dimension not in DIMENSIONS
    ):
        raise ValueError("Dimension inconnue.")

    if row_dimension == column_dimension:
        raise ValueError(
            "Les deux axes doivent être différents."
        )

    if not measure_keys:
        raise ValueError(
            "Sélectionnez au moins une mesure."
        )

    for key in filters:
        if key not in DIMENSIONS:
            raise ValueError("Filtre inconnu.")

    measure_set = (
        "{"
        + ", ".join(
            MEASURES[key]["mdx"]
            for key in measure_keys
        )
        + "}"
    )

    row_set = build_dimension_set(
        row_dimension,
        filters,
    )

    axis_dimensions = [row_dimension]

    if column_dimension is not None:

        column_set = build_dimension_set(
            column_dimension,
            filters,
        )

        row_set = (
            f"CrossJoin({row_set}, {column_set})"
        )

        axis_dimensions.append(column_dimension)

    source = f"[{SSAS_CUBE}]"

    # Filtres sur les attributs absents des axes

    for dimension_key in filters:

        if dimension_key in axis_dimensions:
            continue

        filter_set = build_dimension_set(
            dimension_key,
            filters,
        )

        source = f"""
(
    SELECT
        {filter_set} ON COLUMNS
    FROM {source}
)
"""

    return f"""
SELECT
    {measure_set} ON COLUMNS,

    NON EMPTY
        {row_set}
        DIMENSION PROPERTIES MEMBER_CAPTION
    ON ROWS

FROM {source}
"""
