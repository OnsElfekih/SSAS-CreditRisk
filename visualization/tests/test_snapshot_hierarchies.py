import math

from services.snapshot_service import (
    get_hierarchies_metadata,
)

from services.snapshot_hierarchies import (
    get_snapshot_hierarchy_level,
    get_snapshot_hierarchy_children,
    get_snapshot_hierarchy_parent,
)


MEASURES = [
    "credit_count",
    "credit_amount",
    "actual_risk",
    "predicted_risk",
    "actual_rate",
    "predicted_rate",
]


def main():

    print("=" * 70)
    print("VALIDATION DES HIERARCHIES SNAPSHOT")
    print("=" * 70)

    # ==============================================
    # TEST 1 - Tous les niveaux
    # ==============================================

    print("\nTEST 1 - Validation des niveaux")

    expected = {
        "age": [1, 2, 5, 53],
        "duration": [1, 3, 5],
        "purpose": [1, 5, 10],
    }

    for key, counts in expected.items():

        print(f"\nHierarchie : {key}")

        for index, count in enumerate(counts):

            result = get_snapshot_hierarchy_level(
                key,
                index,
                MEASURES,
            )

            assert len(result) == count

            assert result["credit_count"].sum() == 1000

            assert result["credit_amount"].sum() == 3271258

            assert result["actual_risk"].sum() == 300

            assert result["predicted_risk"].sum() == 635

            print(
                f"Niveau {index} : "
                f"{len(result)} membres, "
                f"1000 credits - SUCCES"
            )

    print("SUCCES")

    # ==============================================
    # TEST 2 - Drill-down depuis la racine
    # ==============================================

    print("\nTEST 2 - Drill-down des ages")

    root = get_snapshot_hierarchy_level(
        "age", 0, MEASURES
    )

    root_name = root.iloc[0]["member_unique_name"]

    groups = get_snapshot_hierarchy_children(
        "age",
        root_name,
        MEASURES,
    )

    assert len(groups) == 2

    assert groups["credit_count"].tolist() == [
        149, 851
    ]

    print(groups.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 3 - Drill-down vers les tranches
    # ==============================================

    print("\nTEST 3 - Drill-down du groupe >=25")

    parent = groups[
        groups["member_caption"] == ">=25"
    ].iloc[0]

    parent_name = parent["member_unique_name"]

    children = get_snapshot_hierarchy_children(
        "age",
        parent_name,
        MEASURES,
    )

    assert children["member_caption"].tolist() == [
        "25-34",
        "35-44",
        "45-54",
        "55+",
    ]

    assert children["credit_count"].tolist() == [
        399, 251, 122, 79
    ]

    assert children["credit_count"].sum() == 851

    assert children["actual_risk"].sum() == 239

    print(children.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 4 - Roll-up
    # ==============================================

    print("\nTEST 4 - Roll-up vers le groupe")

    child_name = children.iloc[0][
        "member_unique_name"
    ]

    result = get_snapshot_hierarchy_parent(
        "age",
        child_name,
        MEASURES,
    )

    assert len(result) == 1

    assert result.iloc[0]["member_caption"] == ">=25"

    assert result.iloc[0]["credit_count"] == 851

    assert math.isclose(
        result.iloc[0]["actual_rate"],
        239 / 851,
    )

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 5 - Retour a la racine
    # ==============================================

    print("\nTEST 5 - Roll-up vers le total")

    result = get_snapshot_hierarchy_parent(
        "age",
        parent_name,
        MEASURES,
    )

    assert len(result) == 1

    assert result.iloc[0]["credit_count"] == 1000

    assert result.iloc[0]["member_unique_name"] == (
        root_name
    )

    assert math.isclose(
        result.iloc[0]["actual_rate"],
        0.30,
    )

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 6 - Hierarchie des durees
    # ==============================================

    print("\nTEST 6 - Drill-down des durees")

    groups_duration = get_snapshot_hierarchy_level(
        "duration",
        1,
        MEASURES,
    )

    medium = groups_duration[
        groups_duration["member_caption"] == "Moyen"
    ].iloc[0]

    result = get_snapshot_hierarchy_children(
        "duration",
        medium["member_unique_name"],
        MEASURES,
    )

    assert result["member_caption"].tolist() == [
        "13-24", "25-36"
    ]

    assert result["credit_count"].tolist() == [
        411, 143
    ]

    assert result["credit_count"].sum() == 554

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 7 - Hierarchie des objets
    # ==============================================

    print("\nTEST 7 - Drill-down des objets")

    categories = get_snapshot_hierarchy_level(
        "purpose",
        1,
        MEASURES,
    )

    other = categories[
        categories["member_caption"] == "Autre"
    ].iloc[0]

    result = get_snapshot_hierarchy_children(
        "purpose",
        other["member_unique_name"],
        MEASURES,
    )

    assert len(result) == 1

    assert result.iloc[0]["member_caption"] == "other"

    assert result.iloc[0]["credit_count"] == 12

    print(result.to_string(index=False))
    print("SUCCES")

    # ==============================================
    # TEST 8 - Conservation parent-enfant
    # ==============================================

    print("\nTEST 8 - Conservation parent-enfant")

    metadata = get_hierarchies_metadata()

    checked_relations = 0

    for key, hierarchy in metadata.items():

        for level in hierarchy["levels"][:-1]:

            parents = get_snapshot_hierarchy_level(
                key,
                level["level_index"],
                MEASURES,
            )

            for _, parent in parents.iterrows():

                children = get_snapshot_hierarchy_children(
                    key,
                    parent["member_unique_name"],
                    MEASURES,
                )

                for measure in [
                    "credit_count",
                    "credit_amount",
                    "actual_risk",
                    "predicted_risk",
                ]:

                    assert children[measure].sum() == (
                        parent[measure]
                    )

                checked_relations += len(children)

    assert checked_relations == 83

    print(f"{checked_relations} relations validees")
    print("SUCCES")

    # ==============================================
    # TEST 9 - Limites de navigation
    # ==============================================

    print("\nTEST 9 - Limites de navigation")

    leaves = get_snapshot_hierarchy_level(
        "age",
        3,
        MEASURES,
    )

    leaf_name = leaves.iloc[0]["member_unique_name"]

    result = get_snapshot_hierarchy_children(
        "age",
        leaf_name,
        MEASURES,
    )

    assert result.empty

    result = get_snapshot_hierarchy_parent(
        "age",
        root_name,
        MEASURES,
    )

    assert result.empty

    print("SUCCES")

    print("\n" + "=" * 70)
    print("VALIDATION : 9/9")
    print("=" * 70)


if __name__ == "__main__":
    main()