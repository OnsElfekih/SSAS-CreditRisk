
import pandas as pd

from services.model_evaluation_service import (
    get_model_evaluation,
    get_dataset_split,
    get_segment_evaluation,
)

from services.model_evaluation_charts import (
    dataset_split_chart,
    confusion_matrix_chart,
    segment_performance_chart,
    segment_errors_chart,
    segment_cost_chart,
)

from services.model_evaluation_display import (
    prepare_segment_metrics,
    prepare_segment_table,
    format_evaluation_value,
)


print("=" * 70)
print("VALIDATION DES COMPOSANTS D'EVALUATION")
print("=" * 70)


evaluation = get_model_evaluation().iloc[0]

splits = get_dataset_split()

segments = prepare_segment_metrics(
    get_segment_evaluation("age")
)


# ==================================================
# TEST 1 - Formatage
# ==================================================

assert format_evaluation_value(
    0.60, "accuracy"
) == "60,00 %"

assert format_evaluation_value(
    0.54, "average_cost"
) == "0,54"

assert format_evaluation_value(
    float("nan"), "recall"
) == "N/D"

print("\nTEST 1 - Formatage : SUCCES")


# ==================================================
# TEST 2 - Mesures indéfinies
# ==================================================

sample = pd.DataFrame({
    "tp": [0],
    "fp": [0],
    "fn": [0],
    "precision": [0.0],
    "recall": [0.0],
    "f1_score": [0.0],
})

prepared = prepare_segment_metrics(sample)

assert pd.isna(prepared.iloc[0]["precision"])
assert pd.isna(prepared.iloc[0]["recall"])
assert pd.isna(prepared.iloc[0]["f1_score"])

print("TEST 2 - Mesures indefinies : SUCCES")


# ==================================================
# TEST 3 - Répartition Train / Test
# ==================================================

fig = dataset_split_chart(splits)

assert len(fig.data) == 1
assert list(fig.data[0].values) == [800, 200]

print("TEST 3 - Repartition Train/Test : SUCCES")


# ==================================================
# TEST 4 - Matrice de confusion
# ==================================================

fig = confusion_matrix_chart(evaluation)

assert len(fig.data) == 1

trace = fig.data[0]

# Verification du type de graphique
assert trace.type == "heatmap"

# Verification des valeurs et des libelles
assert [
    list(row)
    for row in trace.text
] == [
    ["67<br>Vrais négatifs", "73<br>Faux positifs"],
    ["7<br>Faux négatifs", "53<br>Vrais positifs"],
]

# Verification des codes de coloration
assert [
    list(row)
    for row in trace.z
] == [
    [1, 0],
    [0, 1],
]

# Verification de l'ordre des classes
expected_labels = [
    "Good — Faible risque",
    "Bad — Risque élevé",
]

assert list(trace.x) == expected_labels
assert list(trace.y) == expected_labels

print("TEST 4 - Matrice de confusion : SUCCES")



# ==================================================
# TEST 5 - Graphique des performances
# ==================================================

fig = segment_performance_chart(
    segments,
    "Tranche d'âge",
    ["accuracy", "precision", "recall", "f1_score"],
)

assert len(fig.data) == 4

assert all(
    len(trace.x) == 5
    for trace in fig.data
)

print("TEST 5 - Performances par segment : SUCCES")


# ==================================================
# TEST 6 - Graphique des erreurs
# ==================================================

fig = segment_errors_chart(
    segments,
    "Tranche d'âge",
)

assert len(fig.data) == 2

assert sum(fig.data[0].y) == 73
assert sum(fig.data[1].y) == 7

print("TEST 6 - Erreurs par segment : SUCCES")


# ==================================================
# TEST 7 - Graphiques des coûts
# ==================================================

fig = segment_cost_chart(
    segments,
    "Tranche d'âge",
)

assert sum(fig.data[0].y) == 108

fig = segment_cost_chart(
    segments,
    "Tranche d'âge",
    normalized=True,
)

assert len(fig.data[0].y) == 5

print("TEST 7 - Couts des erreurs : SUCCES")


# ==================================================
# TEST 8 - Tableau analytique
# ==================================================

table = prepare_segment_table(
    segments,
    "Tranche d'âge",
    [
        "credit_count",
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "fp",
        "fn",
        "error_cost",
        "average_cost",
    ],
)

assert table.shape == (5, 10)

print("\nTEST 8 - Tableau analytique")

print(table.to_string(index=False))

print("SUCCES")


print("\n" + "=" * 70)
print("Validation : 8/8")
print("=" * 70)
