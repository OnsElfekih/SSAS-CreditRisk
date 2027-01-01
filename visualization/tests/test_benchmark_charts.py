
import numpy as np

from services.benchmark_service import (
    load_benchmark_data,
    filter_benchmark_data,
)

from services.benchmark_charts import (
    execution_time_chart,
    scalability_chart,
    execution_distribution_chart,
    speedup_chart,
    performance_gain_chart,
    cache_effect_chart,
)


print("=" * 70)
print("VALIDATION DES GRAPHIQUES DU BENCHMARK")
print("=" * 70)


data = load_benchmark_data()

statistics = data["statistics"]
raw = data["raw"]
comparison = data["comparison"]
cache_effects = data["cache_effects"]


# Configuration de test

volume = 1000000
cache = "Warm"

selected_statistics = filter_benchmark_data(
    statistics,
    volume=volume,
    cache=cache,
)

selected_raw = filter_benchmark_data(
    raw,
    volume=volume,
    cache=cache,
)

selected_comparison = filter_benchmark_data(
    comparison,
    volume=volume,
    cache=cache,
)

selected_cache = filter_benchmark_data(
    cache_effects,
    volume=volume,
)

all_warm_statistics = filter_benchmark_data(
    statistics,
    cache=cache,
)

all_warm_comparison = filter_benchmark_data(
    comparison,
    cache=cache,
)


# ==================================================
# TEST 1 - Temps moyens
# ==================================================

fig = execution_time_chart(
    selected_statistics,
    metric="Mean_ms",
)

assert len(fig.data) == 3

values = [
    float(trace.y[0])
    for trace in fig.data
]

np.testing.assert_allclose(
    values,
    [427.900770, 436.023475, 5.855275],
    rtol=0,
    atol=0.000001,
)

print("\nTEST 1 - Temps moyens : SUCCES")


# ==================================================
# TEST 2 - Temps medians
# ==================================================

fig = execution_time_chart(
    selected_statistics,
    metric="Median_ms",
)

assert len(fig.data) == 3

values = [
    float(trace.y[0])
    for trace in fig.data
]

np.testing.assert_allclose(
    values,
    [420.50685, 433.77675, 4.49195],
    rtol=0,
    atol=0.000001,
)

print("TEST 2 - Temps medians : SUCCES")


# ==================================================
# TEST 3 - Passage a l'echelle
# ==================================================

fig = scalability_chart(
    all_warm_statistics,
    logarithmic=False,
)

assert len(fig.data) == 3

for trace in fig.data:

    assert len(trace.x) == 4

    assert list(trace.x) == [
        1000,
        10000,
        100000,
        1000000,
    ]

assert fig.layout.xaxis.type == "log"
assert fig.layout.yaxis.type == "linear"

print("TEST 3 - Passage a l'echelle : SUCCES")


# ==================================================
# TEST 4 - Echelle logarithmique
# ==================================================

fig = scalability_chart(
    all_warm_statistics,
    logarithmic=True,
)

assert fig.layout.yaxis.type == "log"

print("TEST 4 - Echelle logarithmique : SUCCES")


# ==================================================
# TEST 5 - Distribution des executions
# ==================================================

fig = execution_distribution_chart(
    selected_raw
)

assert len(fig.data) == 3

assert sum(
    len(trace.y)
    for trace in fig.data
) == 60

for trace in fig.data:

    assert len(trace.y) == 20

print("TEST 5 - Distribution des executions : SUCCES")


# ==================================================
# TEST 6 - Facteurs d'acceleration
# ==================================================

fig = speedup_chart(
    all_warm_comparison
)

assert len(fig.data) == 2

for trace in fig.data:

    assert len(trace.y) == 4

values = [
    float(trace.y[-1])
    for trace in fig.data
]

np.testing.assert_allclose(
    values,
    [73.079534, 74.466780],
    rtol=0,
    atol=0.000001,
)

print("TEST 6 - Facteurs d'acceleration : SUCCES")


# ==================================================
# TEST 7 - Gains positifs et negatifs
# ==================================================

fig = performance_gain_chart(
    selected_comparison
)

assert len(fig.data) == 1
assert len(fig.data[0].y) == 3

assert any(
    value < 0
    for value in fig.data[0].y
)

assert sum(
    value > 98
    for value in fig.data[0].y
) == 2

print("TEST 7 - Gains positifs et negatifs : SUCCES")


# ==================================================
# TEST 8 - Effet du cache
# ==================================================

fig = cache_effect_chart(
    selected_cache
)

assert len(fig.data) == 2

for trace in fig.data:

    assert len(trace.y) == 3

np.testing.assert_allclose(
    list(fig.data[0].y),
    [427.900770, 436.023475, 5.855275],
    rtol=0,
    atol=0.000001,
)

np.testing.assert_allclose(
    list(fig.data[1].y),
    [474.411195, 507.225610, 34.837680],
    rtol=0,
    atol=0.000001,
)

print("TEST 8 - Effet du cache : SUCCES")


print("\n" + "=" * 70)
print("Validation : 8/8")
print("=" * 70)
