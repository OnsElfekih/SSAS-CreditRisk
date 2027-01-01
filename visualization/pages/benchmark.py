
import streamlit as st

from services.benchmark_service import (
    load_benchmark_data,
    filter_benchmark_data,
    ENGINES,
    ENGINE_LABELS,
    CACHE_LABELS,
    VOLUMES,
    VOLUME_LABELS,
)

from services.benchmark_charts import (
    execution_time_chart,
    scalability_chart,
    execution_distribution_chart,
    speedup_chart,
    performance_gain_chart,
    cache_effect_chart,
)

from services.formatting import format_number


# ==================================================
# 1. En-tete
# ==================================================

st.title("Comparaison des performances")

st.caption(
    "Étude expérimentale des performances de SQL OLTP, "
    "SQL DW et SSAS multidimensionnel."
)

st.divider()


# ==================================================
# 2. Chargement des resultats
# ==================================================

try:

    with st.spinner(
        "Chargement des résultats expérimentaux..."
    ):

        data = load_benchmark_data()

except Exception as error:

    st.error(
        "Impossible de charger les résultats "
        "expérimentaux."
    )

    st.caption(str(error))
    st.stop()


statistics = data["statistics"]
raw = data["raw"]
comparison = data["comparison"]
cache_effects = data["cache_effects"]


# ==================================================
# 3. Configuration de l'analyse
# ==================================================

with st.container(border=True):

    st.subheader("Configuration de l'analyse")

    col1, col2, col3 = st.columns(3)

    with col1:

        volume = st.selectbox(
            "Volume de données",
            options=VOLUMES,
            index=len(VOLUMES) - 1,
            format_func=lambda value: VOLUME_LABELS[value],
        )

    with col2:

        cache = st.selectbox(
            "État du cache",
            options=["Warm", "Cold"],
            format_func=lambda value: CACHE_LABELS[value],
        )

    with col3:

        metric = st.selectbox(
            "Indicateur de temps",
            options=["Mean_ms", "Median_ms"],
            format_func=lambda value: {
                "Mean_ms": "Temps moyen",
                "Median_ms": "Temps médian",
            }[value],
        )

    logarithmic = st.checkbox(
        "Utiliser une échelle logarithmique "
        "pour les courbes et les distributions",
        value=False,
    )

    st.caption(
        "Les facteurs d'accélération, les gains et "
        "les effets du cache reposent sur les temps moyens."
    )


# ==================================================
# 4. Filtrage des resultats
# ==================================================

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

all_cache_statistics = filter_benchmark_data(
    statistics,
    cache=cache,
)

all_cache_comparison = filter_benchmark_data(
    comparison,
    cache=cache,
)

if any(
    frame.empty
    for frame in [
        selected_statistics,
        selected_raw,
        selected_comparison,
        selected_cache,
        all_cache_statistics,
        all_cache_comparison,
    ]
):

    st.warning(
        "Aucun résultat disponible pour cette configuration."
    )

    st.stop()


# ==================================================
# 5. Indicateurs cles
# ==================================================

st.divider()

st.subheader("Indicateurs clés de performance")

indexed_statistics = selected_statistics.set_index(
    "Engine"
)

metric_label = (
    "Temps moyen"
    if metric == "Mean_ms"
    else "Temps médian"
)

cols = st.columns(3)

for col, engine in zip(cols, ENGINES):

    value = indexed_statistics.loc[engine, metric]

    col.metric(
        label=ENGINE_LABELS[engine],
        value=f"{format_number(value, 2)} ms",
        border=True,
        help=metric_label,
    )


ssas_comparison = selected_comparison[
    selected_comparison["Target"] == "SSAS"
].set_index("Baseline")

oltp_speedup = ssas_comparison.loc[
    "OLTP", "Speedup"
]

dw_speedup = ssas_comparison.loc[
    "DW", "Speedup"
]

oltp_gain = ssas_comparison.loc[
    "OLTP", "Gain_pct"
]

dw_gain = ssas_comparison.loc[
    "DW", "Gain_pct"
]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Accélération SSAS / OLTP",
    f"{format_number(oltp_speedup, 2)}×",
    border=True,
)

col2.metric(
    "Accélération SSAS / DW",
    f"{format_number(dw_speedup, 2)}×",
    border=True,
)

col3.metric(
    "Gain SSAS / OLTP",
    f"{format_number(oltp_gain, 2)} %",
    border=True,
)

col4.metric(
    "Gain SSAS / DW",
    f"{format_number(dw_gain, 2)} %",
    border=True,
)

st.caption(
    "Les gains et les accélérations sont calculés "
    "à partir des temps moyens."
)


# ==================================================
# 6. Comparaison des temps
# ==================================================

st.divider()

st.subheader("Comparaison des temps d'exécution")

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.plotly_chart(
            execution_time_chart(
                selected_statistics,
                metric=metric,
            ),
            width="stretch",
        )

with col2:

    with st.container(border=True):

        st.plotly_chart(
            execution_distribution_chart(
                selected_raw,
                logarithmic=logarithmic,
            ),
            width="stretch",
        )

st.caption(
    "Chaque distribution représente les 20 exécutions "
    "mesurées pour un moteur. Les valeurs extrêmes "
    "sont conservées."
)


# ==================================================
# 7. Passage a l'echelle
# ==================================================

st.divider()

st.subheader("Passage à l'échelle")

st.caption(
    "Évolution des performances lorsque le volume "
    "passe de 1 000 à 1 000 000 de crédits."
)

with st.container(border=True):

    st.plotly_chart(
        scalability_chart(
            all_cache_statistics,
            metric=metric,
            logarithmic=logarithmic,
        ),
        width="stretch",
    )

with st.container(border=True):

    st.plotly_chart(
        speedup_chart(
            all_cache_comparison
        ),
        width="stretch",
    )

st.caption(
    "Ces graphiques couvrent les quatre volumes "
    "pour l'état du cache sélectionné."
)


# ==================================================
# 8. Gains et effets du cache
# ==================================================

st.divider()

st.subheader("Gains de performance et effet du cache")

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.plotly_chart(
            performance_gain_chart(
                selected_comparison
            ),
            width="stretch",
        )

with col2:

    with st.container(border=True):

        st.plotly_chart(
            cache_effect_chart(
                selected_cache
            ),
            width="stretch",
        )

st.caption(
    "Un gain négatif indique que le moteur cible "
    "est plus lent que le moteur de référence. "
    "Le graphique du cache compare systématiquement "
    "les conditions à chaud et à froid."
)


# ==================================================
# 9. Gains lies au cache
# ==================================================

st.subheader("Réduction du temps grâce au cache")

indexed_cache = selected_cache.set_index("Engine")

cols = st.columns(3)

for col, engine in zip(cols, ENGINES):

    gain = indexed_cache.loc[
        engine, "Cache_Gain_pct"
    ]

    col.metric(
        ENGINE_LABELS[engine],
        f"{format_number(gain, 2)} %",
        border=True,
    )


# ==================================================
# 10. Tableau comparatif
# ==================================================

st.divider()

with st.container(border=True):

    st.subheader("Tableau comparatif des performances")

    table = selected_statistics.set_index(
        "Engine"
    ).reindex(ENGINES).reset_index()

    table["Engine"] = table["Engine"].map(
        ENGINE_LABELS
    )

    table = table[
        [
            "Engine",
            "N",
            "Mean_ms",
            "Median_ms",
            "Min_ms",
            "Max_ms",
            "StdDev_ms",
        ]
    ]

    for column in [
        "Mean_ms",
        "Median_ms",
        "Min_ms",
        "Max_ms",
        "StdDev_ms",
    ]:

        table[column] = table[column].map(
            lambda value: format_number(value, 2)
        )

    table = table.rename(
        columns={
            "Engine": "Moteur",
            "N": "Exécutions",
            "Mean_ms": "Moyenne (ms)",
            "Median_ms": "Médiane (ms)",
            "Min_ms": "Minimum (ms)",
            "Max_ms": "Maximum (ms)",
            "StdDev_ms": "Écart-type (ms)",
        }
    )

    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
    )


# ==================================================
# 11. Observations
# ==================================================

st.subheader("Principales observations")

fastest_engine = selected_statistics.loc[
    selected_statistics[metric].idxmin()
]

ssas_cache_gain = indexed_cache.loc[
    "SSAS", "Cache_Gain_pct"
]

col1, col2, col3 = st.columns(3)

with col1:

    with st.container(border=True):

        st.caption("Moteur le plus rapide")

        st.metric(
            ENGINE_LABELS[fastest_engine["Engine"]],
            f"{format_number(fastest_engine[metric], 2)} ms",
        )

        st.caption(metric_label)

with col2:

    with st.container(border=True):

        st.caption("Accélération de SSAS face au DW")

        st.metric(
            "SQL DW → SSAS",
            f"{format_number(dw_speedup, 2)}×",
        )

        st.caption("Sur les temps moyens")

with col3:

    with st.container(border=True):

        st.caption("Influence du cache sur SSAS")

        st.metric(
            "Réduction du temps moyen",
            f"{format_number(ssas_cache_gain, 2)} %",
        )

        st.caption("Cache froid comparé au cache chaud")


# ==================================================
# 12. Protocole experimental
# ==================================================

st.divider()

with st.expander("Protocole expérimental et limites"):

    st.markdown(
        """
        **Expérience : E02 — Dice**

        La même analyse multidimensionnelle est exécutée
        sur les trois architectures.

        - SQL OLTP : base relationnelle normalisée.
        - SQL DW : entrepôt de données en étoile.
        - SSAS : cube multidimensionnel interrogé en MDX.

        **Configuration expérimentale**

        - 4 volumes : 1 000, 10 000, 100 000 et
          1 000 000 de crédits.
        - 3 moteurs.
        - 2 états du cache.
        - 20 exécutions par configuration.
        - 480 mesures individuelles.

        Le chronométrage inclut l'exécution de la requête
        et la lecture des résultats. L'ouverture des
        connexions et la réinitialisation des caches
        sont exclues.

        **Limites**

        - Les grands volumes sont obtenus par réplication
          synthétique du jeu de données initial.
        - Les mécanismes de cache de SQL Server et SSAS
          sont différents.
        - Les résultats dépendent de l'environnement
          matériel et logiciel utilisé.
        - Le coût de traitement du cube n'est pas inclus.
        - Les gains observés concernent la requête E02
          et ne sont pas généralisables à toutes les
          requêtes analytiques.
        """
    )

st.caption(
    "Source : résultats expérimentaux finaux — "
    "E02_Final_All_Volumes."
)
