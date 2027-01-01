import math

import pandas as pd

from services.snapshot_olap import (
    get_snapshot_dimension_members,
    get_snapshot_analysis_data,
)

from services.pivot_service import (
    create_pivot_table,
)


AGE_ORDER = [
    "19-24",
    "25-34",
    "35-44",
    "45-54",
    "55+",
]

DURATION_ORDER = [
    "Court",
    "Moyen",
    "Long",
]


def main():

    print("=" * 70)
    print("VALIDATION DU PIVOT SNAPSHOT")
    print("=" * 70)

    # ==============================================
    # TEST 1 - Construction du Pivot
    # ==============================================

    print("\nTEST 1 - Pivot age x duree")

    df = get_snapshot_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=[
            "credit_count",
            "actual_rate",
        ],
    )

    pivot = create_pivot_table(
        df,
        "age",
        "duration",
        "actual_rate",
    )

    assert pivot.shape == (5, 3)

    assert pivot.index.tolist() == AGE_ORDER

    assert pivot.columns.tolist() == DURATION_ORDER

    print((pivot * 100).round(2).to_string())
    print("SUCCES")

    # ==============================================
    # TEST 2 - Verification des 15 valeurs
    # ==============================================

    print("\nTEST 2 - Comparaison avec E06")

    expected = [
        [31.58, 42.31, 71.43],
        [26.89, 32.79, 54.55],
        [12.63, 28.68, 35.00],
        [15.09, 25.86, 45.45],
        [17.14, 31.43, 55.56],
    ]

    for i in range(5):

        for j in range(3):

            actual = round(
                pivot.iloc[i, j] * 100,
                2,
            )

            assert math.isclose(
                actual,
                expected[i][j],
                abs_tol=1e-9,
            )

    print("15/15 valeurs concordantes")
    print("SUCCES")

    # ==============================================
    # TEST 3 - Permutation des axes
    # ==============================================

    print("\nTEST 3 - Permutation des axes")

    reversed_df = get_snapshot_analysis_data(
        row_dimension="duration",
        column_dimension="age",
        measure_keys=["actual_rate"],
    )

    reversed_pivot = create_pivot_table(
        reversed_df,
        "duration",
        "age",
        "actual_rate",
    )

    assert reversed_pivot.shape == (3, 5)

    pd.testing.assert_frame_equal(
        reversed_pivot,
        pivot.T,
    )

    print(
        (reversed_pivot * 100)
        .round(2)
        .to_string()
    )

    print("SUCCES")

    # ==============================================
    # TEST 4 - Conservation des effectifs
    # ==============================================

    print("\nTEST 4 - Conservation des effectifs")

    count_pivot = create_pivot_table(
        df,
        "age",
        "duration",
        "credit_count",
    )

    assert count_pivot.sum().sum() == 1000

    print(count_pivot.to_string())
    print("Total : 1000 credits")
    print("SUCCES")

    # ==============================================
    # TEST 5 - Pivot avec filtres
    # ==============================================

    print("\nTEST 5 - Pivot avec Dice")

    age_members = get_snapshot_dimension_members(
        "age"
    )

    duration_members = get_snapshot_dimension_members(
        "duration"
    )

    filtered = get_snapshot_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=["credit_count"],
        filters={
            "age": [
                age_members["19-24"],
                age_members["25-34"],
            ],
            "duration": [
                duration_members["Moyen"],
                duration_members["Long"],
            ],
        },
    )

    filtered_pivot = create_pivot_table(
        filtered,
        "age",
        "duration",
        "credit_count",
    )

    assert filtered_pivot.shape == (2, 2)

    assert filtered_pivot.values.tolist() == [
        [78, 14],
        [247, 33],
    ]

    assert filtered_pivot.sum().sum() == 372

    print(filtered_pivot.to_string())
    print("Total : 372 credits")
    print("SUCCES")

    # ==============================================
    # TEST 6 - Axes identiques
    # ==============================================

    print("\nTEST 6 - Validation des axes")

    try:

        create_pivot_table(
            df,
            "age",
            "age",
            "actual_rate",
        )

    except ValueError:

        print("Axes identiques rejetes")
        print("SUCCES")

    else:

        raise AssertionError(
            "Les axes identiques ont ete acceptes."
        )

    # ==============================================
    # TEST 7 - Segments dupliques
    # ==============================================

    print("\nTEST 7 - Segments dupliques")

    duplicated = pd.concat(
        [df, df.iloc[[0]]],
        ignore_index=True,
    )

    try:

        create_pivot_table(
            duplicated,
            "age",
            "duration",
            "actual_rate",
        )

    except ValueError:

        print("Segments dupliques rejetes")
        print("SUCCES")

    else:

        raise AssertionError(
            "Les segments dupliques ont ete acceptes."
        )

    print("\n" + "=" * 70)
    print("VALIDATION : 7/7")
    print("=" * 70)


if __name__ == "__main__":
    main()