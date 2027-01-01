
from config.translations import translate_member

from services.olap_service import (
    get_analysis_data,
    create_pivot_table,
)

from services.olap_display import (
    format_measure,
    prepare_display_table,
    prepare_display_pivot,
    create_analysis_chart,
)


print("=" * 70)
print("VALIDATION DES COMPOSANTS D'AFFICHAGE OLAP")
print("=" * 70)


# ==================================================
# TEST 1 : Traductions
# ==================================================

assert translate_member(
    "housing", "own"
) == "Propriétaire"

assert translate_member(
    "checking", "no checking"
) == "Sans compte courant"

assert translate_member(
    "dataset_split", "train"
) == "Entraînement"

assert translate_member(
    "age", "19-24"
) == "19-24"

print("\nTEST 1 - Traductions : SUCCES")


# ==================================================
# TEST 2 : Formatage
# ==================================================

assert format_measure(
    0.30, "actual_rate"
) == "30,00 %"

assert format_measure(
    1000, "credit_count"
) == "1 000"

assert format_measure(
    3271.258, "average_amount"
) == "3 271,26 DM"

assert format_measure(
    20.903, "average_duration"
) == "20,90 mois"

print("TEST 2 - Formatage : SUCCES")


# ==================================================
# TEST 3 : Tableau analytique
# ==================================================

measure_keys = [
    "credit_count",
    "actual_rate",
    "predicted_rate",
]

df = get_analysis_data(
    row_dimension="housing",
    measure_keys=measure_keys,
)

display = prepare_display_table(
    df,
    ["housing"],
    measure_keys,
)

print("\nTEST 3 - Tableau analytique")
print(display.to_string(index=False))

assert len(display) == 3

assert "Propriétaire" in display[
    "Logement"
].values

assert "Taux de risque réel" in display.columns

print("SUCCES")


# ==================================================
# TEST 4 : Tableau croisé
# ==================================================

df_cross = get_analysis_data(
    row_dimension="age",
    column_dimension="duration",
    measure_keys=measure_keys,
)

pivot = create_pivot_table(
    df_cross,
    "age",
    "duration",
    "actual_rate",
)

display_pivot = prepare_display_pivot(
    pivot,
    "age",
    "duration",
    "actual_rate",
)

print("\nTEST 4 - Tableau croise")
print(display_pivot)

assert display_pivot.shape == (5, 3)

assert display_pivot.loc[
    "19-24", "Long"
] == "71,43 %"

print("SUCCES")


# ==================================================
# TEST 5 : Graphique simple
# ==================================================

fig = create_analysis_chart(
    df,
    "housing",
    "actual_rate",
)

assert len(fig.data) == 1

assert fig.layout.yaxis.ticksuffix == " %"

print("\nTEST 5 - Graphique simple : SUCCES")


# ==================================================
# TEST 6 : Graphique croisé
# ==================================================

fig_cross = create_analysis_chart(
    df_cross,
    "age",
    "actual_rate",
    "duration",
)

assert len(fig_cross.data) == 3

print("TEST 6 - Graphique croise : SUCCES")


print("\n" + "=" * 70)
print("Validation : 6/6")
print("=" * 70)
