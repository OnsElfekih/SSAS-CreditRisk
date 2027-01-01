
import numpy as np

from services.olap_service import (
    get_analysis_data,
    create_pivot_table,
    get_dimension_members,
)


MEASURE_KEYS = [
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


def compare_pivots(first, second):

    for measure in MEASURE_KEYS:

        pivot_a = create_pivot_table(
            first,
            "age",
            "duration",
            measure,
        )

        pivot_b = create_pivot_table(
            second,
            "duration",
            "age",
            measure,
        )

        transposed = pivot_b.T.reindex(
            index=pivot_a.index,
            columns=pivot_a.columns,
        )

        assert pivot_a.shape == pivot_b.T.shape

        np.testing.assert_allclose(
            pivot_a.to_numpy(dtype=float),
            transposed.to_numpy(dtype=float),
            rtol=0,
            atol=0.000001,
            equal_nan=True,
        )

        print(f"{measure} : SUCCES")


results = []


# TEST 1 : Analyse croisée complète

print("=" * 70)
print("TEST 1 - ANALYSE CROISEE")
print("=" * 70)

try:

    original = get_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=MEASURE_KEYS,
    )

    assert len(original) == 15

    assert int(
        original["credit_count"].sum()
    ) == 1000

    assert int(
        original["actual_risk"].sum()
    ) == 300

    pivot = create_pivot_table(
        original,
        "age",
        "duration",
        "actual_rate",
    )

    assert pivot.shape == (5, 3)

    print((pivot * 100).round(2))

    print("Dimensions :", pivot.shape)
    print("SUCCES")

    results.append(True)

except Exception as error:

    print("ECHEC :", repr(error))
    results.append(False)


# TEST 2 : Inversion des axes

print("\n" + "=" * 70)
print("TEST 2 - INVERSION DES AXES")
print("=" * 70)

try:

    inverted = get_analysis_data(
        row_dimension="duration",
        column_dimension="age",
        measure_keys=MEASURE_KEYS,
    )

    pivot = create_pivot_table(
        inverted,
        "duration",
        "age",
        "actual_rate",
    )

    assert pivot.shape == (3, 5)

    print((pivot * 100).round(2))

    print("\nComparaison des neuf mesures :")

    compare_pivots(original, inverted)

    print("SUCCES")

    results.append(True)

except Exception as error:

    print("ECHEC :", repr(error))
    results.append(False)


# TEST 3 : Pivot avec filtres Dice

print("\n" + "=" * 70)
print("TEST 3 - PIVOT AVEC FILTRES")
print("=" * 70)

try:

    age_members = get_dimension_members("age")

    duration_members = get_dimension_members(
        "duration"
    )

    filters = {
        "age": [
            age_members["19-24"],
            age_members["25-34"],
        ],
        "duration": [
            duration_members["Moyen"],
            duration_members["Long"],
        ],
    }

    filtered = get_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=MEASURE_KEYS,
        filters=filters,
    )

    filtered_inverted = get_analysis_data(
        row_dimension="duration",
        column_dimension="age",
        measure_keys=MEASURE_KEYS,
        filters=filters,
    )

    assert len(filtered) == 4

    assert int(
        filtered["credit_count"].sum()
    ) == 372

    assert int(
        filtered["actual_risk"].sum()
    ) == 142

    assert int(
        filtered["predicted_risk"].sum()
    ) == 286

    pivot = create_pivot_table(
        filtered,
        "age",
        "duration",
        "actual_rate",
    )

    assert pivot.shape == (2, 2)

    print((pivot * 100).round(2))

    print("\nComparaison des neuf mesures :")

    compare_pivots(
        filtered,
        filtered_inverted,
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
