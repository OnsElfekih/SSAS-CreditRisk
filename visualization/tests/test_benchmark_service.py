
import numpy as np

from services.benchmark_service import (
    load_benchmark_data,
    filter_benchmark_data,
    get_ssas_comparisons,
    VOLUMES,
    ENGINES,
    CACHE_MODES,
)


print("=" * 70)
print("VALIDATION DES RESULTATS EXPERIMENTAUX")
print("=" * 70)


data = load_benchmark_data()

raw = data["raw"]
statistics = data["statistics"]
comparison = data["comparison"]
cache_effects = data["cache_effects"]


# ==================================================
# TEST 1 - Chargement des fichiers
# ==================================================

assert len(raw) == 480
assert len(statistics) == 24
assert len(comparison) == 24
assert len(cache_effects) == 12

print("\nTEST 1 - Chargement des fichiers")

for key, df in data.items():

    print(f"{key}: {len(df)} lignes")

print("SUCCES")


# ==================================================
# TEST 2 - Protocole experimental
# ==================================================

assert set(raw["Volume"]) == set(VOLUMES)
assert set(raw["Engine"]) == set(ENGINES)
assert set(raw["Cache"]) == set(CACHE_MODES)

groups = raw.groupby(
    ["Volume", "Engine", "Cache"]
)

assert groups.ngroups == 24

assert (groups.size() == 20).all()

for _, group in groups:

    assert set(group["Execution"]) == set(
        range(1, 21)
    )

assert (raw["Time_ms"] > 0).all()
assert (raw["Rows"] == 4).all()
assert (raw["Columns"] == 8).all()

assert set(raw["Experiment"]) == {"E02_Dice"}

print("\nTEST 2 - Protocole experimental")
print("24 groupes de 20 executions")
print("480 mesures individuelles")
print("SUCCES")


# ==================================================
# TEST 3 - Coherence des statistiques
# ==================================================

recalculated = groups["Time_ms"].agg(
    N="count",
    Mean_ms="mean",
    Median_ms="median",
    Min_ms="min",
    Max_ms="max",
    StdDev_ms="std",
).reset_index()

keys = ["Volume", "Engine", "Cache"]

merged = statistics.merge(
    recalculated,
    on=keys,
    suffixes=("_csv", "_calc"),
    validate="one_to_one",
)

assert len(merged) == 24

for column in [
    "N",
    "Mean_ms",
    "Median_ms",
    "Min_ms",
    "Max_ms",
    "StdDev_ms",
]:

    np.testing.assert_allclose(
        merged[f"{column}_csv"],
        merged[f"{column}_calc"],
        rtol=0,
        atol=0.000001,
    )

print("\nTEST 3 - Coherence des statistiques")
print("144 valeurs statistiques verifiees")
print("SUCCES")


# ==================================================
# TEST 4 - Comparaisons entre moteurs
# ==================================================

assert not comparison.duplicated(
    ["Volume", "Cache", "Baseline", "Target"]
).any()

assert set(comparison["Experiment"]) == {"E02_Dice"}

expected_pairs = {
    ("OLTP", "DW"),
    ("OLTP", "SSAS"),
    ("DW", "SSAS"),
}

for _, group in comparison.groupby(
    ["Volume", "Cache"]
):

    assert set(
        zip(group["Baseline"], group["Target"])
    ) == expected_pairs

means = statistics.set_index(
    ["Volume", "Cache", "Engine"]
)["Mean_ms"]

for _, row in comparison.iterrows():

    baseline = means.loc[
        row["Volume"],
        row["Cache"],
        row["Baseline"],
    ]

    target = means.loc[
        row["Volume"],
        row["Cache"],
        row["Target"],
    ]

    expected = [
        baseline,
        target,
        baseline - target,
        baseline / target,
        (baseline - target) / baseline * 100,
    ]

    actual = [
        row["Baseline_ms"],
        row["Target_ms"],
        row["Difference_ms"],
        row["Speedup"],
        row["Gain_pct"],
    ]

    np.testing.assert_allclose(
        actual,
        expected,
        rtol=0,
        atol=0.000001,
    )

print("\nTEST 4 - Comparaisons entre moteurs")
print("24 comparaisons verifiees")
print("SUCCES")


# ==================================================
# TEST 5 - Effets du cache
# ==================================================

assert not cache_effects.duplicated(
    ["Volume", "Engine"]
).any()

for _, row in cache_effects.iterrows():

    warm = means.loc[
        row["Volume"],
        "Warm",
        row["Engine"],
    ]

    cold = means.loc[
        row["Volume"],
        "Cold",
        row["Engine"],
    ]

    gain = (cold - warm) / cold * 100

    np.testing.assert_allclose(
        [
            row["Warm_Mean_ms"],
            row["Cold_Mean_ms"],
            row["Cache_Gain_pct"],
        ],
        [warm, cold, gain],
        rtol=0,
        atol=0.000001,
    )

print("\nTEST 5 - Effets du cache")
print("12 comparaisons verifiees")
print("SUCCES")


# ==================================================
# TEST 6 - Filtrage des donnees
# ==================================================

filtered = filter_benchmark_data(
    raw,
    volume=1000000,
    cache="Warm",
    engines=["SSAS"],
)

assert len(filtered) == 20

assert (filtered["Engine"] == "SSAS").all()

assert (filtered["Volume"] == 1000000).all()

assert (filtered["Cache"] == "Warm").all()

print("\nTEST 6 - Filtrage des donnees")
print("SUCCES")


# ==================================================
# TEST 7 - Resultats SSAS a 1 million
# ==================================================

result = get_ssas_comparisons(
    comparison,
    volume=1000000,
    cache="Warm",
)

assert len(result) == 2

assert set(result["Baseline"]) == {"OLTP", "DW"}

assert (result["Target"] == "SSAS").all()

assert (result["Speedup"] > 70).all()

assert (result["Gain_pct"] > 98).all()

print("\nTEST 7 - Resultats SSAS a 1 million")

print(
    result[
        [
            "Baseline",
            "Target",
            "Baseline_ms",
            "Target_ms",
            "Speedup",
            "Gain_pct",
        ]
    ].to_string(index=False)
)

print("SUCCES")


print("\n" + "=" * 70)
print("Validation : 7/7")
print("=" * 70)
