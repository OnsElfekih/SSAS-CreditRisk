import pandas as pd

from config.olap_catalog import (
    DIMENSIONS,
    MEASURES,
    HIERARCHIES,
)

from services.olap_live_service import (
    get_dimension_members,
    get_analysis_data,
    get_hierarchy_level,
    get_hierarchy_children,
    get_hierarchy_parent,
    create_pivot_table,
)

from services.snapshot_olap import (
    get_snapshot_dimension_members,
    get_snapshot_analysis_data,
)

from services.snapshot_hierarchies import (
    get_snapshot_hierarchy_level,
    get_snapshot_hierarchy_children,
    get_snapshot_hierarchy_parent,
)

from services.snapshot_service import (
    get_hierarchies_metadata,
)

from services.pivot_service import (
    create_pivot_table as create_snapshot_pivot,
)


CREDIT_MEASURES = [
    "credit_count",
    "credit_amount",
    "actual_risk",
    "predicted_risk",
    "actual_rate",
    "predicted_rate",
    "average_amount",
    "average_duration",
    "average_probability",
]

ML_MEASURES = [
    "credit_count",
    "tp",
    "tn",
    "fp",
    "fn",
    "accuracy",
    "precision",
    "recall",
    "f1_score",
    "error_cost",
    "average_cost",
]


# ==================================================
# 1. Comparaison des DataFrames
# ==================================================

def compare_frames(live, snapshot, label):

    try:

        pd.testing.assert_frame_equal(
            live.reset_index(drop=True),
            snapshot.reset_index(drop=True),
            check_dtype=False,
            check_exact=False,
            rtol=1e-8,
            atol=1e-9,
        )

    except AssertionError as error:

        raise AssertionError(
            f"\nECHEC : {label}\n{error}"
        ) from error

    print(
        f"{label} : "
        f"{len(live)} lignes - SUCCES"
    )


# ==================================================
# 2. Comparaison des analyses
# ==================================================

def compare_analysis(
    label,
    row_dimension,
    measure_keys,
    column_dimension=None,
    filters=None,
):

    parameters = {
        "row_dimension": row_dimension,
        "measure_keys": measure_keys,
        "column_dimension": column_dimension,
        "filters": filters,
    }

    live = get_analysis_data(**parameters)

    snapshot = get_snapshot_analysis_data(
        **parameters
    )

    compare_frames(
        live,
        snapshot,
        label,
    )


# ==================================================
# 3. Execution des tests
# ==================================================

def main():

    print("=" * 70)
    print("COMPARAISON DIRECTE SSAS / SNAPSHOT")
    print("=" * 70)

    # ==============================================
    # TEST 1 - Membres des attributs
    # ==============================================

    print("\nTEST 1 - Membres OLAP")

    for key in DIMENSIONS:

        live = get_dimension_members(key)

        snapshot = get_snapshot_dimension_members(
            key
        )

        assert list(live.items()) == list(
            snapshot.items()
        ), f"Membres differents : {key}"

        print(
            f"{key:20s} : "
            f"{len(live)} membres - SUCCES"
        )

    print("17/17 attributs concordants")

    # ==============================================
    # TEST 2 - Analyse des 17 attributs
    # ==============================================

    print("\nTEST 2 - Analyse par attribut")

    for key in DIMENSIONS:

        compare_analysis(
            label=key,
            row_dimension=key,
            measure_keys=CREDIT_MEASURES,
        )

    print("17/17 analyses concordantes")

    # ==============================================
    # TEST 3 - Slice
    # ==============================================

    print("\nTEST 3 - Slice sur le jeu de test")

    split_members = get_dimension_members(
        "dataset_split"
    )

    test_filters = {
        "dataset_split": [
            split_members["test"]
        ]
    }

    compare_analysis(
        label="Evaluation globale Test",
        row_dimension="dataset_split",
        measure_keys=ML_MEASURES,
        filters=test_filters,
    )

    # ==============================================
    # TEST 4 - Dice
    # ==============================================

    print("\nTEST 4 - Dice age et duree")

    age_members = get_dimension_members(
        "age"
    )

    duration_members = get_dimension_members(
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

    compare_analysis(
        label="Experimentation E02",
        row_dimension="age",
        column_dimension="duration",
        measure_keys=CREDIT_MEASURES,
        filters=dice_filters,
    )

    # ==============================================
    # TEST 5 - Analyse financiere
    # ==============================================

    print("\nTEST 5 - Analyse financiere")

    compare_analysis(
        label="Checking x Credit History",
        row_dimension="checking",
        column_dimension="credit_history",
        measure_keys=CREDIT_MEASURES,
    )

    # ==============================================
    # TEST 6 - Evaluation ML par segment
    # ==============================================

    print("\nTEST 6 - Evaluation ML par segment")

    for key in [
        "age",
        "duration",
        "purpose",
        "checking",
    ]:

        compare_analysis(
            label=f"Evaluation Test / {key}",
            row_dimension=key,
            measure_keys=ML_MEASURES,
            filters=test_filters,
        )

    # ==============================================
    # TEST 7 - Niveaux hierarchiques
    # ==============================================

    print("\nTEST 7 - Niveaux hierarchiques")

    level_count = 0

    for key, hierarchy in HIERARCHIES.items():

        for index in range(
            len(hierarchy["levels"])
        ):

            live = get_hierarchy_level(
                key,
                index,
                CREDIT_MEASURES,
            )

            snapshot = get_snapshot_hierarchy_level(
                key,
                index,
                CREDIT_MEASURES,
            )

            compare_frames(
                live,
                snapshot,
                f"{key} / Niveau {index}",
            )

            level_count += 1

    assert level_count == 10

    print("10/10 niveaux concordants")

    # ==============================================
    # TEST 8 - Drill-down
    # ==============================================

    print("\nTEST 8 - Drill-down")

    metadata = get_hierarchies_metadata()

    relation_count = 0

    for key, hierarchy in metadata.items():

        for level in hierarchy["levels"][:-1]:

            for member in level["members"]:

                unique_name = member["unique_name"]

                live = get_hierarchy_children(
                    key,
                    unique_name,
                    CREDIT_MEASURES,
                )

                snapshot = (
                    get_snapshot_hierarchy_children(
                        key,
                        unique_name,
                        CREDIT_MEASURES,
                    )
                )

                compare_frames(
                    live,
                    snapshot,
                    f"{key} / {member['caption']}",
                )

                relation_count += len(live)

    assert relation_count == 83

    print("83/83 relations concordantes")

    # ==============================================
    # TEST 9 - Roll-up
    # ==============================================

    print("\nTEST 9 - Roll-up")

    relation_count = 0

    for key, hierarchy in metadata.items():

        for level in hierarchy["levels"][1:]:

            for member in level["members"]:

                unique_name = member["unique_name"]

                live = get_hierarchy_parent(
                    key,
                    unique_name,
                    CREDIT_MEASURES,
                )

                snapshot = (
                    get_snapshot_hierarchy_parent(
                        key,
                        unique_name,
                        CREDIT_MEASURES,
                    )
                )

                compare_frames(
                    live,
                    snapshot,
                    f"{key} / {member['caption']}",
                )

                relation_count += 1

    assert relation_count == 83

    print("83/83 relations concordantes")

    # ==============================================
    # TEST 10 - Pivot
    # ==============================================

    print("\nTEST 10 - Pivot")

    for row_key, column_key in [
        ("age", "duration"),
        ("duration", "age"),
    ]:

        live = get_analysis_data(
            row_dimension=row_key,
            column_dimension=column_key,
            measure_keys=["actual_rate"],
        )

        snapshot = get_snapshot_analysis_data(
            row_dimension=row_key,
            column_dimension=column_key,
            measure_keys=["actual_rate"],
        )

        live_pivot = create_pivot_table(
            live,
            row_key,
            column_key,
            "actual_rate",
        )

        snapshot_pivot = create_snapshot_pivot(
            snapshot,
            row_key,
            column_key,
            "actual_rate",
        )

        pd.testing.assert_frame_equal(
            live_pivot,
            snapshot_pivot,
            check_dtype=False,
            check_exact=False,
            rtol=1e-8,
            atol=1e-9,
        )

        print(
            f"{row_key} x {column_key} "
            "- SUCCES"
        )

    # ==============================================
    # TEST 11 - Mesures indefinies
    # ==============================================

    print("\nTEST 11 - Mesures indefinies")

    for key in [
        "precision",
        "recall",
        "f1_score",
    ]:

        compare_analysis(
            label=f"Outcome / {key}",
            row_dimension="outcome",
            measure_keys=[
                "credit_count",
                key,
            ],
        )

    # ==============================================
    # TEST 12 - Toutes les mesures de l'explorateur
    # ==============================================

    print("\nTEST 12 - Mesures de l'explorateur")

    compare_analysis(
        label="Toutes les mesures / Dataset Split",
        row_dimension="dataset_split",
        measure_keys=list(MEASURES.keys()),
    )

    print("\n" + "=" * 70)
    print("VALIDATION : 12/12")
    print("PARITE SSAS / SNAPSHOT VALIDEE")
    print("=" * 70)


if __name__ == "__main__":
    main()