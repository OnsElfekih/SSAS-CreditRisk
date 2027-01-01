from services.snapshot_service import (
    load_snapshot_data,
    get_members_metadata,
    filter_snapshot,
    aggregate_snapshot,
)


# ==================================================
# 1. Recuperation des membres
# ==================================================

def get_snapshot_dimension_members(dimension_key):

    metadata = get_members_metadata()

    if dimension_key not in metadata:

        raise ValueError(
            f"Attribut inconnu : {dimension_key}"
        )

    members = sorted(
        metadata[dimension_key]["members"],
        key=lambda item: item["order"],
    )

    return {
        member["caption"]: member["unique_name"]
        for member in members
    }


# ==================================================
# 2. Conversion des filtres MDX
# ==================================================

def resolve_snapshot_filters(filters=None):

    filters = filters or {}

    resolved = {}

    for dimension_key, unique_names in filters.items():

        members = get_snapshot_dimension_members(
            dimension_key
        )

        if not unique_names:

            raise ValueError(
                f"Filtre vide : {dimension_key}"
            )

        reverse_mapping = {
            unique_name: caption
            for caption, unique_name in members.items()
        }

        captions = []

        for unique_name in unique_names:

            if unique_name not in reverse_mapping:

                raise ValueError(
                    f"Membre MDX inconnu : {unique_name}"
                )

            captions.append(
                reverse_mapping[unique_name]
            )

        resolved[dimension_key] = captions

    return resolved


# ==================================================
# 3. Respect de l'ordre SSAS
# ==================================================

def sort_snapshot_segments(
    df,
    dimensions,
    resolved_filters=None,
):

    result = df.copy()

    resolved_filters = resolved_filters or {}

    order_columns = []

    for index, dimension_key in enumerate(dimensions):

        if dimension_key in resolved_filters:

            captions = resolved_filters[dimension_key]

        else:

            captions = list(
                get_snapshot_dimension_members(
                    dimension_key
                ).keys()
            )

        order_mapping = {
            caption: position
            for position, caption in enumerate(captions)
        }

        temporary_column = f"_order_{index}"

        result[temporary_column] = (
            result[dimension_key]
            .astype(str)
            .map(order_mapping)
        )

        if result[temporary_column].isna().any():

            raise ValueError(
                f"Ordre inconnu pour {dimension_key}"
            )

        order_columns.append(temporary_column)

    return (
        result
        .sort_values(order_columns, kind="stable")
        .drop(columns=order_columns)
        .reset_index(drop=True)
    )


# ==================================================
# 4. Analyse multidimensionnelle
# ==================================================

def get_snapshot_analysis_data(
    row_dimension,
    measure_keys,
    column_dimension=None,
    filters=None,
):

    metadata = get_members_metadata()

    if row_dimension not in metadata:

        raise ValueError("Dimension inconnue.")

    if (
        column_dimension is not None
        and column_dimension not in metadata
    ):

        raise ValueError("Dimension inconnue.")

    if row_dimension == column_dimension:

        raise ValueError(
            "Les deux axes doivent etre differents."
        )

    if not measure_keys:

        raise ValueError(
            "Selectionnez au moins une mesure."
        )

    df = load_snapshot_data()

    resolved_filters = resolve_snapshot_filters(
        filters
    )

    df = filter_snapshot(
        df,
        resolved_filters,
    )

    dimensions = [row_dimension]

    if column_dimension is not None:

        dimensions.append(column_dimension)

    result = aggregate_snapshot(
        df,
        group_columns=dimensions,
        measure_keys=measure_keys,
    )

    # Les membres OLAP sont exposes sous forme de texte.

    for dimension_key in dimensions:

        result[dimension_key] = (
            result[dimension_key].astype(str)
        )

    # Reproduction du comportement NON EMPTY.

    result = result.dropna(
        subset=list(measure_keys),
        how="all",
    )

    return sort_snapshot_segments(
        result,
        dimensions,
        resolved_filters,
    )