
from services.olap_service import get_dimension_members
from services.ssas_connection import execute_mdx
from queries.olap import build_analysis_query


COUNT = "[Measures].[Credit Count]"
ACTUAL = "[Measures].[Actual Risk]"

MEASURE_KEYS = [
    "credit_count",
    "credit_amount",
    "actual_risk",
    "predicted_risk",
    "actual_rate",
    "predicted_rate",
]


age_members = get_dimension_members("age")
duration_members = get_dimension_members("duration")
purpose_members = get_dimension_members("purpose")


def run_test(
    title,
    query,
    expected_rows,
    expected_count,
    expected_actual,
):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    try:
        df = execute_mdx(query)

        print(df.to_string(index=False))

        rows = len(df)
        count = int(df[COUNT].sum())
        actual = int(df[ACTUAL].sum())

        print("\nNombre de lignes :", rows)
        print("Nombre de credits :", count)
        print("Credits Bad reels :", actual)

        assert rows == expected_rows
        assert count == expected_count
        assert actual == expected_actual

        print("SUCCES")

        return True

    except Exception as error:
        print("ECHEC :", repr(error))
        return False


results = []


# Test 1 : analyse sans filtre

query = build_analysis_query(
    row_dimension="age",
    measure_keys=MEASURE_KEYS,
)

results.append(
    run_test(
        "TEST 1 - Analyse par age",
        query,
        expected_rows=5,
        expected_count=1000,
        expected_actual=300,
    )
)


# Test 2 : Slice

query = build_analysis_query(
    row_dimension="duration",
    measure_keys=MEASURE_KEYS,
    filters={
        "age": [
            age_members["19-24"]
        ],
    },
)

results.append(
    run_test(
        "TEST 2 - Slice : age 19-24",
        query,
        expected_rows=3,
        expected_count=149,
        expected_actual=61,
    )
)


# Test 3 : Dice

query = build_analysis_query(
    row_dimension="age",
    column_dimension="duration",
    measure_keys=MEASURE_KEYS,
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

results.append(
    run_test(
        "TEST 3 - Dice : age et duree",
        query,
        expected_rows=4,
        expected_count=372,
        expected_actual=142,
    )
)


# Test 4 : filtre sur un autre attribut

query = build_analysis_query(
    row_dimension="age",
    measure_keys=MEASURE_KEYS,
    filters={
        "purpose": [
            purpose_members["Équipement"]
        ],
    },
)

results.append(
    run_test(
        "TEST 4 - Filtre par objet du credit",
        query,
        expected_rows=5,
        expected_count=495,
        expected_actual=132,
    )
)


print("\n" + "=" * 70)
print(f"Validation : {sum(results)}/{len(results)}")
print("=" * 70)

if not all(results):
    raise SystemExit(1)
