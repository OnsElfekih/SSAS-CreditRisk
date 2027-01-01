
from math import isclose

from config.olap_catalog import (
    DIMENSIONS,
    MEASURES,
)

from services.olap_service import (
    get_dimension_members,
    get_analysis_data,
    create_pivot_table,
)


results = []


RISK_MEASURES = [
    "credit_count",
    "actual_risk",
    "predicted_risk",
    "actual_rate",
    "predicted_rate",
    "average_probability",
]


MODEL_MEASURES = [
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


def run_test(title, function):

    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    try:

        function()

        print("SUCCES")
        results.append(True)

    except Exception as error:

        print("ECHEC :", repr(error))
        results.append(False)


# ==================================================
# TEST 1 : Validation des 17 attributs
# ==================================================

def test_all_attributes():

    for key, attribute in DIMENSIONS.items():

        df = get_analysis_data(
            row_dimension=key,
            measure_keys=RISK_MEASURES,
        )

        assert not df.empty

        assert int(
            df["credit_count"].sum()
        ) == 1000

        assert int(
            df["actual_risk"].sum()
        ) == 300

        assert int(
            df["predicted_risk"].sum()
        ) == 635

        print(
            f"{attribute['label']} : "
            f"{len(df)} membres - SUCCES"
        )


# ==================================================
# TEST 2 : Validation des 19 mesures
# ==================================================

def test_all_measures():

    df = get_analysis_data(
        row_dimension="dataset_split",
        measure_keys=list(MEASURES.keys()),
    )

    assert len(df) == 2

    for key in MEASURES:

        assert key in df.columns

        print(f"{key} : SUCCES")

    print("\n", df.to_string(index=False))


# ==================================================
# TEST 3 : Analyse du profil financier
# ==================================================

def test_financial_profile():

    df = get_analysis_data(
        row_dimension="checking",
        column_dimension="credit_history",
        measure_keys=RISK_MEASURES,
    )

    assert int(
        df["credit_count"].sum()
    ) == 1000

    assert int(
        df["actual_risk"].sum()
    ) == 300

    assert int(
        df["predicted_risk"].sum()
    ) == 635

    print(df.to_string(index=False))

    pivot = create_pivot_table(
        df,
        "checking",
        "credit_history",
        "actual_rate",
    )

    print("\nTaux de risque reel (%) :")
    print((pivot * 100).round(2))


# ==================================================
# TEST 4 : Analyse du modèle sur le jeu de test
# ==================================================

def test_model_evaluation():

    split_members = get_dimension_members(
        "dataset_split"
    )

    print("Partitions :", split_members)

    test_member = next(
        unique_name
        for caption, unique_name
        in split_members.items()
        if caption.strip().lower() == "test"
    )

    df = get_analysis_data(
        row_dimension="dataset_split",
        measure_keys=MODEL_MEASURES,
        filters={
            "dataset_split": [test_member],
        },
    )

    assert len(df) == 1

    print(df.to_string(index=False))

    row = df.iloc[0]

    expected = {
        "credit_count": 200,
        "tp": 53,
        "tn": 67,
        "fp": 73,
        "fn": 7,
        "accuracy": 0.60,
        "precision": 53 / 126,
        "recall": 53 / 60,
        "f1_score": 106 / 186,
        "error_cost": 108,
        "average_cost": 0.54,
    }

    for key, value in expected.items():

        assert isclose(
            float(row[key]),
            value,
            rel_tol=0,
            abs_tol=0.000001,
        ), f"Valeur incorrecte : {key}"

        print(f"{key} : SUCCES")


# ==================================================
# TEST 5 : Analyse croisée des prédictions
# ==================================================

def test_confusion_matrix():

    split_members = get_dimension_members(
        "dataset_split"
    )

    test_member = next(
        unique_name
        for caption, unique_name
        in split_members.items()
        if caption.strip().lower() == "test"
    )

    df = get_analysis_data(
        row_dimension="actual_label",
        column_dimension="predicted_label",
        measure_keys=[
            "credit_count",
            "tp",
            "tn",
            "fp",
            "fn",
        ],
        filters={
            "dataset_split": [test_member],
        },
    )

    assert len(df) == 4

    expected = {
        "credit_count": 200,
        "tp": 53,
        "tn": 67,
        "fp": 73,
        "fn": 7,
    }

    for key, value in expected.items():

        assert int(df[key].sum()) == value

    pivot = create_pivot_table(
        df,
        "actual_label",
        "predicted_label",
        "credit_count",
    )

    assert pivot.shape == (2, 2)

    print("Matrice de confusion :")
    print(pivot)


# ==================================================
# TEST 6 : Filtres sur les quatre dimensions
# ==================================================

def test_multidimensional_filters():

    age_members = get_dimension_members("age")

    duration_members = get_dimension_members(
        "duration"
    )

    checking_members = get_dimension_members(
        "checking"
    )

    split_members = get_dimension_members(
        "dataset_split"
    )

    test_member = next(
        unique_name
        for caption, unique_name
        in split_members.items()
        if caption.strip().lower() == "test"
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
        "checking": list(
            checking_members.values()
        ),
        "dataset_split": [
            test_member,
        ],
    }

    df = get_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=RISK_MEASURES,
        filters=filters,
    )

    assert not df.empty

    total = int(
        df["credit_count"].sum()
    )

    assert 0 < total <= 200

    assert set(df["age"]).issubset(
        {"19-24", "25-34"}
    )

    assert set(df["duration"]).issubset(
        {"Moyen", "Long"}
    )

    # Comparer avec la même analyse sans
    # restriction du compte courant.

    reference_filters = filters.copy()
    reference_filters.pop("checking")

    reference = get_analysis_data(
        row_dimension="age",
        column_dimension="duration",
        measure_keys=RISK_MEASURES,
        filters=reference_filters,
    )

    assert int(
        reference["credit_count"].sum()
    ) == total

    print(df.to_string(index=False))
    print("\nNombre de credits :", total)


# ==================================================
# Exécution des tests
# ==================================================

run_test(
    "TEST 1 - VALIDATION DES 17 ATTRIBUTS",
    test_all_attributes,
)

run_test(
    "TEST 2 - VALIDATION DES 19 MESURES",
    test_all_measures,
)

run_test(
    "TEST 3 - ANALYSE DU PROFIL FINANCIER",
    test_financial_profile,
)

run_test(
    "TEST 4 - EVALUATION DU MODELE",
    test_model_evaluation,
)

run_test(
    "TEST 5 - MATRICE DE CONFUSION",
    test_confusion_matrix,
)

run_test(
    "TEST 6 - FILTRES MULTIDIMENSIONNELS",
    test_multidimensional_filters,
)


print("\n" + "=" * 70)
print(f"Validation : {sum(results)}/{len(results)}")
print("=" * 70)

if not all(results):
    raise SystemExit(1)
