import math

import pandas as pd

from services.snapshot_service import (
    PHYSICAL_MEASURES,
    CALCULATED_MEASURES,
    ALL_MEASURES,
    load_snapshot_data,
    get_snapshot_metadata,
    get_members_metadata,
    get_hierarchies_metadata,
    calculate_measures,
    filter_snapshot,
    aggregate_snapshot,
    safe_divide,
)


def assert_close(actual, expected):

    assert math.isclose(
        actual,
        expected,
        rel_tol=1e-9,
        abs_tol=1e-9,
    ), f"{actual} != {expected}"


def main():

    print("=" * 70)
    print("VALIDATION DU MOTEUR SNAPSHOT")
    print("=" * 70)

    # ==============================================
    # TEST 1 - Chargement
    # ==============================================

    print("\nTEST 1 - Chargement des fichiers")

    df = load_snapshot_data()

    assert df.shape == (1000, 39)
    assert df.isna().sum().sum() == 0

    assert len(get_members_metadata()) == 17
    assert len(get_hierarchies_metadata()) == 3

    assert get_snapshot_metadata()[
        "model_version"
    ] == 12

    assert len(PHYSICAL_MEASURES) == 12
    assert len(CALCULATED_MEASURES) == 10
    assert len(ALL_MEASURES) == 22

    print("1000 lignes, 39 colonnes, 22 mesures")
    print("SUCCES")

    # ==============================================
    # TEST 2 - Agregation globale
    # ==============================================

    print("\nTEST 2 - Indicateurs globaux")

    values = calculate_measures(df)

    assert values["credit_count"] == 1000
    assert values["credit_amount"] == 3271258
    assert values["actual_risk"] == 300
    assert values["predicted_risk"] == 635

    assert_close(
        values["average_amount"], 3271.258
    )

    assert_close(
        values["average_duration"], 20.903
    )

    assert_close(
        values["actual_rate"], 0.30
    )

    assert_close(
        values["predicted_rate"], 0.635
    )

    for key in [
        "credit_count",
        "credit_amount",
        "average_amount",
        "average_duration",
        "actual_rate",
        "predicted_rate",
        "average_probability",
    ]:

        print(f"{key}: {values[key]}")

    print("SUCCES")

    # ==============================================
    # TEST 3 - Slice sur le jeu de test
    # ==============================================

    print("\nTEST 3 - Evaluation du modele")

    test = filter_snapshot(
        df,
        {"dataset_split": ["test"]},
    )

    values = calculate_measures(test)

    assert values["credit_count"] == 200
    assert values["tp"] == 53
    assert values["tn"] == 67
    assert values["fp"] == 73
    assert values["fn"] == 7
    assert values["error_cost"] == 108

    assert_close(values["accuracy"], 0.60)

    assert_close(
        values["precision"], 53 / 126
    )

    assert_close(
        values["recall"], 53 / 60
    )

    assert_close(
        values["f1_score"], 106 / 186
    )

    assert_close(
        values["average_cost"], 0.54
    )

    for key in [
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "average_cost",
    ]:

        print(f"{key}: {values[key]}")

    print("SUCCES")

    # ==============================================
    # TEST 4 - Agregation par age
    # ==============================================

    print("\nTEST 4 - Analyse par age")

    result = aggregate_snapshot(
        df,
        group_columns=["age"],
        measure_keys=[
            "credit_count",
            "actual_risk",
            "actual_rate",
        ],
    )

    assert len(result) == 5

    assert result["credit_count"].sum() == 1000

    expected_counts = {
        "19-24": 149,
        "25-34": 399,
        "35-44": 251,
        "45-54": 122,
        "55+": 79,
    }

    assert result.set_index("age")[
        "credit_count"
    ].to_dict() == expected_counts

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 5 - Dice age et duree
    # ==============================================

    print("\nTEST 5 - Dice multidimensionnel")

    filtered = filter_snapshot(
        df,
        {
            "age": ["19-24", "25-34"],
            "duration": ["Moyen", "Long"],
        },
    )

    result = aggregate_snapshot(
        filtered,
        group_columns=["age", "duration"],
        measure_keys=[
            "credit_count",
            "credit_amount",
            "actual_risk",
            "predicted_risk",
            "actual_rate",
            "predicted_rate",
        ],
    )

    assert len(result) == 4

    assert result["credit_count"].sum() == 372

    assert result["credit_amount"].sum() == 1452412

    assert result["actual_risk"].sum() == 142

    assert result["predicted_risk"].sum() == 286

    expected = {
        ("19-24", "Moyen"): (78, 241415, 33, 66),
        ("19-24", "Long"): (14, 103418, 10, 13),
        ("25-34", "Moyen"): (247, 857860, 81, 176),
        ("25-34", "Long"): (33, 249719, 18, 31),
    }

    for _, row in result.iterrows():

        key = (row["age"], row["duration"])

        count, amount, actual, predicted = (
            expected[key]
        )

        assert row["credit_count"] == count
        assert row["credit_amount"] == amount
        assert row["actual_risk"] == actual
        assert row["predicted_risk"] == predicted

        assert_close(
            row["actual_rate"],
            actual / count,
        )

        assert_close(
            row["predicted_rate"],
            predicted / count,
        )

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 6 - Divisions par zero
    # ==============================================

    print("\nTEST 6 - Mesures indefinies")

    assert pd.isna(safe_divide(0, 0))
    assert pd.isna(safe_divide(10, 0))

    assert_close(safe_divide(0, 10), 0)

    empty = df.iloc[0:0]

    values = calculate_measures(empty)

    for key in ALL_MEASURES:

        assert pd.isna(values[key])

    no_positive = df[
        df["actual_risk"].eq(0)
        & df["predicted_risk"].eq(0)
    ]

    values = calculate_measures(no_positive)

    assert pd.isna(values["precision"])
    assert pd.isna(values["recall"])
    assert pd.isna(values["f1_score"])

    assert_close(values["accuracy"], 1)

    print("SUCCES")

    # ==============================================
    # TEST 7 - Conservation des agregations
    # ==============================================

    print("\nTEST 7 - Conservation des totaux")

    result = aggregate_snapshot(
        df,
        group_columns=["age", "duration"],
        measure_keys=PHYSICAL_MEASURES,
    )

    assert len(result) == 15

    global_values = calculate_measures(df)

    for key in PHYSICAL_MEASURES:

        assert_close(
            result[key].sum(),
            global_values[key],
        )

    print("15 segments, 12 mesures conservees")
    print("SUCCES")

    print("\n" + "=" * 70)
    print("VALIDATION : 7/7")
    print("=" * 70)


if __name__ == "__main__":
    main()