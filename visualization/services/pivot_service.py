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