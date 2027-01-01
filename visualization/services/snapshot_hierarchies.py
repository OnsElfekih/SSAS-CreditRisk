import pandas as pd

from services.snapshot_service import (
    load_snapshot_data,
    get_hierarchies_metadata,
    calculate_measures,
    ALL_MEASURES,
)


# ==================================================
# 1. Recuperation d'une hierarchie
# ==================================================

def get_hierarchy(hierarchy_key):

    metadata = get_hierarchies_metadata()

    if hierarchy_key not in metadata:

        raise ValueError(
            f"Hierarchie inconnue : {hierarchy_key}"
        )

    return metadata[hierarchy_key]


# ==================================================
# 2. Recherche d'un membre
# ==================================================

def find_member(hierarchy_key, member_unique_name):

    hierarchy = get_hierarchy(hierarchy_key)

    for level in hierarchy["levels"]:

        for member in level["members"]:

            if member["unique_name"] == member_unique_name:

                return level, member

    raise ValueError(
        f"Membre hierarchique inconnu : "
        f"{member_unique_name}"
    )


# ==================================================
# 3. Selection des credits d'un membre
# ==================================================

def filter_hierarchy_member(
    df,
    hierarchy_key,
    member_unique_name,
):

    result = df.copy()

    current_name = member_unique_name

    while current_name is not None:

        level, member = find_member(
            hierarchy_key,
            current_name,
        )

        column = level["snapshot_column"]

        if column is not None:

            result = result[
                result[column]
                .astype(str)
                .eq(member["caption"])
            ]

        current_name = member["parent"]

    return result


# ==================================================
# 4. Calcul des mesures des membres
# ==================================================

def build_hierarchy_result(
    hierarchy_key,
    members,
    measure_keys,
):

    if not measure_keys:

        raise ValueError(
            "Selectionnez au moins une mesure."
        )

    for key in measure_keys:

        if key not in ALL_MEASURES:

            raise ValueError(
                f"Mesure inconnue : {key}"
            )

    df = load_snapshot_data()

    rows = []

    for member in members:

        segment = filter_hierarchy_member(
            df,
            hierarchy_key,
            member["unique_name"],
        )

        values = calculate_measures(segment)

        row = {
            "member_caption": member["caption"],
            "member_unique_name":
                member["unique_name"],
        }

        row.update({
            key: values[key]
            for key in measure_keys
        })

        rows.append(row)

    result = pd.DataFrame(
        rows,
        columns=[
            "member_caption",
            "member_unique_name",
        ] + list(measure_keys),
    )

    # Reproduction de NON EMPTY

    return result.dropna(
        subset=list(measure_keys),
        how="all",
    ).reset_index(drop=True)


# ==================================================
# 5. Recuperation d'un niveau
# ==================================================

def get_snapshot_hierarchy_level(
    hierarchy_key,
    level_index,
    measure_keys,
):

    hierarchy = get_hierarchy(hierarchy_key)

    levels = hierarchy["levels"]

    if not 0 <= level_index < len(levels):

        raise ValueError(
            "Niveau hierarchique invalide."
        )

    members = sorted(
        levels[level_index]["members"],
        key=lambda member: member["order"],
    )

    return build_hierarchy_result(
        hierarchy_key,
        members,
        measure_keys,
    )


# ==================================================
# 6. Drill-down
# ==================================================

def get_snapshot_hierarchy_children(
    hierarchy_key,
    member_unique_name,
    measure_keys,
):

    _, parent = find_member(
        hierarchy_key,
        member_unique_name,
    )

    children = []

    for child_name in parent["children"]:

        _, child = find_member(
            hierarchy_key,
            child_name,
        )

        children.append(child)

    return build_hierarchy_result(
        hierarchy_key,
        children,
        measure_keys,
    )


# ==================================================
# 7. Roll-up
# ==================================================

def get_snapshot_hierarchy_parent(
    hierarchy_key,
    member_unique_name,
    measure_keys,
):

    _, member = find_member(
        hierarchy_key,
        member_unique_name,
    )

    parent_name = member["parent"]

    if parent_name is None:

        parents = []

    else:

        _, parent = find_member(
            hierarchy_key,
            parent_name,
        )

        parents = [parent]

    return build_hierarchy_result(
        hierarchy_key,
        parents,
        measure_keys,
    )