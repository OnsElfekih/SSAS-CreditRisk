
from config.settings import SSAS_CUBE

from config.olap_catalog import (
    HIERARCHIES,
    MEASURES,
)


def build_measure_set(measure_keys):
    """Construire l'ensemble des mesures MDX."""

    if not measure_keys:
        raise ValueError(
            "Sélectionnez au moins une mesure."
        )

    return (
        "{"
        + ", ".join(
            MEASURES[key]["mdx"]
            for key in measure_keys
        )
        + "}"
    )


def build_hierarchy_query(
    hierarchy_key,
    level_index,
    measure_keys,
):
    """Analyser un niveau complet de la hiérarchie."""

    hierarchy = HIERARCHIES[hierarchy_key]
    levels = hierarchy["levels"]

    if not 0 <= level_index < len(levels):
        raise ValueError(
            "Niveau hiérarchique invalide."
        )

    level = levels[level_index]["mdx"]

    measure_set = build_measure_set(
        measure_keys
    )

    return f"""
SELECT
    {measure_set} ON COLUMNS,

    NON EMPTY
        {level}.Members
        DIMENSION PROPERTIES
            MEMBER_CAPTION,
            MEMBER_UNIQUE_NAME
    ON ROWS

FROM [{SSAS_CUBE}]
"""


def validate_member(
    hierarchy_key,
    member_unique_name,
):
    """Vérifier la hiérarchie du membre."""

    hierarchy = HIERARCHIES[hierarchy_key]

    prefix = hierarchy["mdx"] + "."

    if not member_unique_name.startswith(prefix):
        raise ValueError(
            "Membre incompatible avec la hiérarchie."
        )


def build_children_query(
    hierarchy_key,
    member_unique_name,
    measure_keys,
):
    """Drill-down : récupérer les enfants du membre."""

    validate_member(
        hierarchy_key,
        member_unique_name,
    )

    measure_set = build_measure_set(
        measure_keys
    )

    return f"""
SELECT
    {measure_set} ON COLUMNS,

    NON EMPTY
        {member_unique_name}.Children
        DIMENSION PROPERTIES
            MEMBER_CAPTION,
            MEMBER_UNIQUE_NAME
    ON ROWS

FROM [{SSAS_CUBE}]
"""


def build_parent_query(
    hierarchy_key,
    member_unique_name,
    measure_keys,
):
    """Roll-up : récupérer le parent du membre."""

    validate_member(
        hierarchy_key,
        member_unique_name,
    )

    measure_set = build_measure_set(
        measure_keys
    )

    return f"""
SELECT
    {measure_set} ON COLUMNS,

    NON EMPTY
        {{{member_unique_name}.Parent}}
        DIMENSION PROPERTIES
            MEMBER_CAPTION,
            MEMBER_UNIQUE_NAME
    ON ROWS

FROM [{SSAS_CUBE}]
"""
