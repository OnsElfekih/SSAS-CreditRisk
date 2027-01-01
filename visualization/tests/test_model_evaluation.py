
import math

from services.model_evaluation_service import (
    get_model_evaluation,
    get_dataset_split,
    get_segment_evaluation,
)


print("=" * 70)
print("VALIDATION DE L'EVALUATION DU MODELE")
print("=" * 70)


# ==================================================
# TEST 1 - Répartition des données
# ==================================================

print("\nTEST 1 - Repartition Train / Test")

splits = get_dataset_split()

print(splits.to_string(index=False))

counts = dict(zip(
    splits["dataset_split"],
    splits["credit_count"],
))

assert counts["train"] == 800
assert counts["test"] == 200
assert splits["credit_count"].sum() == 1000

print("SUCCES")


# ==================================================
# TEST 2 - Evaluation globale
# ==================================================

print("\nTEST 2 - Evaluation globale")

evaluation = get_model_evaluation()

assert len(evaluation) == 1

row = evaluation.iloc[0]

print(evaluation.T.to_string(header=False))

expected_counts = {
    "credit_count": 200,
    "actual_risk": 60,
    "predicted_risk": 126,
    "correct_prediction": 120,
    "tp": 53,
    "tn": 67,
    "fp": 73,
    "fn": 7,
    "error_cost": 108,
}

for key, expected in expected_counts.items():

    assert row[key] == expected, (
        f"{key} : {row[key]} != {expected}"
    )

print("SUCCES")


# ==================================================
# TEST 3 - Mesures calculees
# ==================================================

print("\nTEST 3 - Mesures calculees")

expected_metrics = {
    "accuracy": 120 / 200,
    "precision": 53 / 126,
    "recall": 53 / 60,
    "f1_score": 106 / 186,
    "average_cost": 108 / 200,
}

for key, expected in expected_metrics.items():

    observed = float(row[key])

    assert math.isclose(
        observed,
        expected,
        rel_tol=0,
        abs_tol=0.000001,
    ), f"{key} : {observed} != {expected}"

    print(f"{key}: {observed:.6f}")

print("SUCCES")


# ==================================================
# TEST 4 - Matrice de confusion
# ==================================================

print("\nTEST 4 - Matrice de confusion")

assert (
    row["tp"]
    + row["tn"]
    + row["fp"]
    + row["fn"]
) == row["credit_count"]

assert (
    row["tp"] + row["tn"]
) == row["correct_prediction"]

assert (
    row["tp"] + row["fn"]
) == row["actual_risk"]

assert (
    row["tp"] + row["fp"]
) == row["predicted_risk"]

assert (
    5 * row["fn"] + row["fp"]
) == row["error_cost"]

print("SUCCES")


# ==================================================
# TEST 5 - Evaluation multidimensionnelle
# ==================================================

print("\nTEST 5 - Evaluation par segment")

for dimension_key in [
    "age",
    "duration",
    "purpose",
]:

    print("\nAttribut :", dimension_key)

    df = get_segment_evaluation(
        dimension_key
    )

    print(df[
        [
            "segment",
            "credit_count",
            "accuracy",
            "precision",
            "recall",
            "f1_score",
            "fp",
            "fn",
            "error_cost",
        ]
    ].to_string(index=False))

    for key, expected in expected_counts.items():

        assert df[key].sum() == expected, (
            f"{dimension_key} - {key}"
        )

    for _, segment in df.iterrows():

        assert (
            segment["tp"]
            + segment["tn"]
            + segment["fp"]
            + segment["fn"]
        ) == segment["credit_count"]

        assert (
            5 * segment["fn"] + segment["fp"]
        ) == segment["error_cost"]

    print("SUCCES")


print("\n" + "=" * 70)
print("Validation : 5/5")
print("=" * 70)
