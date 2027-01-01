
from math import isclose

from config.olap_catalog import HIERARCHIES

from services.olap_service import (
    get_hierarchy_level,
    get_hierarchy_children,
    get_hierarchy_parent,
)


MEASURE_KEYS = [
    "credit_count",
    "credit_amount",
    "actual_risk",
    "predicted_risk",
    "actual_rate",
    "predicted_rate",
]


def validate_data(
    df,
    expected_count,
    expected_actual,
    expected_rows=None,
):
    assert not df.empty, "Resultat vide"

    if expected_rows is not None:
        assert len(df) == expected_rows

    assert int(
        df["credit_count"].sum()
    ) == expected_count

    assert int(
        df["actual_risk"].sum()
    ) == expected_actual

    # Vérifier les taux calculés par SSAS

    for _, row in df.iterrows():

        count = int(row["credit_count"])

        if count == 0:
            continue

        assert isclose(
            float(row["actual_rate"]),
            int(row["actual_risk"]) / count,
            abs_tol=0.000001,
        )

        assert isclose(
            float(row["predicted_rate"]),
            int(row["predicted_risk"]) / count,
            abs_tol=0.000001,
        )


def show_result(df):

    print(df.to_string(index=False))

    print("\nNombre de lignes :", len(df))

    print(
        "Nombre de credits :",
        int(df["credit_count"].sum()),
    )

    print(
        "Credits Bad reels :",
        int(df["actual_risk"].sum()),
    )


results = []


# TEST 1 : Tous les niveaux des trois hiérarchies

print("=" * 70)
print("TEST 1 - VALIDATION DES NIVEAUX")
print("=" * 70)

try:

    for key, hierarchy in HIERARCHIES.items():

        print("\n", hierarchy["label"])

        for index, level in enumerate(
            hierarchy["levels"]
        ):

            df = get_hierarchy_level(
                key,
                index,
                MEASURE_KEYS,
            )

            validate_data(
                df,
                expected_count=1000,
                expected_actual=300,
            )

            print(
                f"Niveau {index} - "
                f"{level['label']} : "
                f"{len(df)} membres, "
                "1000 credits - SUCCES"
            )

    results.append(True)

except Exception as error:

    print("ECHEC :", repr(error))
    results.append(False)


# TEST 2 : Drill-down du total vers les groupes d'âge

print("\n" + "=" * 70)
print("TEST 2 - DRILL-DOWN DU TOTAL")
print("=" * 70)

try:

    root = get_hierarchy_level(
        "age",
        0,
        MEASURE_KEYS,
    )

    root_member = root.iloc[0][
        "member_unique_name"
    ]

    groups = get_hierarchy_children(
        "age",
        root_member,
        MEASURE_KEYS,
    )

    show_result(groups)

    validate_data(
        groups,
        expected_count=1000,
        expected_actual=300,
        expected_rows=2,
    )

    print("SUCCES")
    results.append(True)

except Exception as error:

    print("ECHEC :", repr(error))
    results.append(False)


# TEST 3 : Drill-down du groupe de 25 ans et plus

print("\n" + "=" * 70)
print("TEST 3 - DRILL-DOWN VERS LES TRANCHES")
print("=" * 70)

try:

    groups = get_hierarchy_level(
        "age",
        1,
        MEASURE_KEYS,
    )

    selected_group = groups[
        groups["credit_count"] == 851
    ].iloc[0]

    bands = get_hierarchy_children(
        "age",
        selected_group["member_unique_name"],
        MEASURE_KEYS,
    )

    show_result(bands)

    validate_data(
        bands,
        expected_count=851,
        expected_actual=239,
        expected_rows=4,
    )

    assert set(
        bands["member_caption"]
    ) == {
        "25-34",
        "35-44",
        "45-54",
        "55+",
    }

    print("SUCCES")
    results.append(True)

except Exception as error:

    print("ECHEC :", repr(error))
    results.append(False)


# TEST 4 : Roll-up de la tranche 25-34

print("\n" + "=" * 70)
print("TEST 4 - ROLL-UP VERS LE GROUPE")
print("=" * 70)

try:

    bands = get_hierarchy_level(
        "age",
        2,
        MEASURE_KEYS,
    )

    selected_band = bands[
        bands["member_caption"] == "25-34"
    ].iloc[0]

    parent = get_hierarchy_parent(
        "age",
        selected_band["member_unique_name"],
        MEASURE_KEYS,
    )

    show_result(parent)

    validate_data(
        parent,
        expected_count=851,
        expected_actual=239,
        expected_rows=1,
    )

    print("SUCCES")
    results.append(True)

except Exception as error:

    print("ECHEC :", repr(error))
    results.append(False)


# TEST 5 : Roll-up du groupe vers le total

print("\n" + "=" * 70)
print("TEST 5 - ROLL-UP VERS LE TOTAL")
print("=" * 70)

try:

    groups = get_hierarchy_level(
        "age",
        1,
        MEASURE_KEYS,
    )

    selected_group = groups[
        groups["credit_count"] == 851
    ].iloc[0]

    parent = get_hierarchy_parent(
        "age",
        selected_group["member_unique_name"],
        MEASURE_KEYS,
    )

    show_result(parent)

    validate_data(
        parent,
        expected_count=1000,
        expected_actual=300,
        expected_rows=1,
    )

    print("SUCCES")
    results.append(True)

except Exception as error:

    print("ECHEC :", repr(error))
    results.append(False)


print("\n" + "=" * 70)
print(f"Validation : {sum(results)}/{len(results)}")
print("=" * 70)

if not all(results):
    raise SystemExit(1)
