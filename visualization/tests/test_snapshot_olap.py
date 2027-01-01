import math

from services.snapshot_service import (
    get_members_metadata,
)

from services.snapshot_olap import (
    get_snapshot_dimension_members,
    resolve_snapshot_filters,
    get_snapshot_analysis_data,
)


def main():

    print("=" * 70)
    print("VALIDATION OLAP SNAPSHOT")
    print("=" * 70)

    # ==============================================
    # TEST 1 - Membres des 17 attributs
    # ==============================================

    print("\nTEST 1 - Membres OLAP")

    metadata = get_members_metadata()

    total = 0

    for key in metadata:

        members = get_snapshot_dimension_members(key)

        assert len(members) == len(
            metadata[key]["members"]
        )

        total += len(members)

        print(f"{key:20s}: {len(members)} membres")

    assert len(metadata) == 17
    assert total == 63

    print("SUCCES")

    # ==============================================
    # TEST 2 - Ordre des membres
    # ==============================================

    print("\nTEST 2 - Ordre SSAS")

    result = get_snapshot_analysis_data(
        row_dimension="age",
        measure_keys=[
            "credit_count",
            "actual_rate",
        ],
    )

    assert result["age"].tolist() == [
        "19-24",
        "25-34",
        "35-44",
        "45-54",
        "55+",
    ]

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 3 - Conversion des identifiants MDX
    # ==============================================

    print("\nTEST 3 - Conversion des filtres MDX")

    split_members = get_snapshot_dimension_members(
        "dataset_split"
    )

    filters = {
        "dataset_split": [
            split_members["test"]
        ]
    }

    resolved = resolve_snapshot_filters(filters)

    assert resolved == {
        "dataset_split": ["test"]
    }

    print(filters)
    print(resolved)
    print("SUCCES")

    # ==============================================
    # TEST 4 - Slice
    # ==============================================

    print("\nTEST 4 - Slice sur le jeu de test")

    result = get_snapshot_analysis_data(
        row_dimension="dataset_split",
        measure_keys=[
            "credit_count",
            "accuracy",
            "precision",
            "recall",
            "f1_score",
        ],
        filters=filters,
    )

    assert len(result) == 1

    row = result.iloc[0]

    assert row["dataset_split"] == "test"
    assert row["credit_count"] == 200

    assert math.isclose(
        row["accuracy"],
        0.60,
    )

    assert math.isclose(
        row["f1_score"],
        106 / 186,
    )

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 5 - Dice
    # ==============================================

    print("\nTEST 5 - Dice age et duree")

    age_members = get_snapshot_dimension_members(
        "age"
    )

    duration_members = get_snapshot_dimension_members(
        "duration"
    )

    dice_filters = {
        "age": [
            age_members["19-24"],
            age_members["25-34"],
        ],
        "duration": [
            duration_members["Moyen"],
            duration_members["Long"],
        ],
    }

    measures = [
        "credit_count",
        "credit_amount",
        "actual_risk",
        "predicted_risk",
        "actual_rate",
        "predicted_rate",
    ]

    result = get_snapshot_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=measures,
        filters=dice_filters,
    )

    assert len(result) == 4

    assert list(zip(
        result["age"],
        result["duration"],
    )) == [
        ("19-24", "Moyen"),
        ("19-24", "Long"),
        ("25-34", "Moyen"),
        ("25-34", "Long"),
    ]

    assert result["credit_count"].tolist() == [
        78, 14, 247, 33
    ]

    assert result["credit_count"].sum() == 372
    assert result["credit_amount"].sum() == 1452412
    assert result["actual_risk"].sum() == 142
    assert result["predicted_risk"].sum() == 286

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 6 - Filtre hors des axes
    # ==============================================

    print("\nTEST 6 - Filtre hors des axes")

    result = get_snapshot_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=["credit_count"],
        filters=filters,
    )

    assert result["credit_count"].sum() == 200

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 7 - Identifiant MDX invalide
    # ==============================================

    print("\nTEST 7 - Validation des filtres")

    try:

        resolve_snapshot_filters({
            "age": ["invalid_member"]
        })

    except ValueError:

        print("Identifiant invalide rejete")
        print("SUCCES")

    else:

        raise AssertionError(
            "Le filtre invalide a ete accepte."
        )

    print("\n" + "=" * 70)
    print("VALIDATION : 7/7")
    print("=" * 70)


if __name__ == "__main__":
    main()