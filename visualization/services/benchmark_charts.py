
import plotly.express as px
import plotly.graph_objects as go

from services.charts import style_chart
from services.formatting import format_number

from services.benchmark_service import (
    ENGINES,
    ENGINE_LABELS,
    CACHE_LABELS,
    VOLUME_LABELS,
    VOLUMES,
)


# ==================================================
# 1. Configuration graphique
# ==================================================

ENGINE_COLORS = {
    "OLTP": "#F59E0B",
    "DW": "#8B5CF6",
    "SSAS": "#3B82F6",
}

CACHE_COLORS = {
    "Warm": "#10B981",
    "Cold": "#64748B",
}

ENGINE_ORDER = [
    ENGINE_LABELS[engine]
    for engine in ENGINES
]

DISPLAY_ENGINE_COLORS = {
    ENGINE_LABELS[key]: value
    for key, value in ENGINE_COLORS.items()
}


# ==================================================
# 2. Comparaison des temps d'execution
# ==================================================

def execution_time_chart(
    df,
    metric="Mean_ms",
):

    result = df.copy()

    result["Moteur"] = result["Engine"].map(
        ENGINE_LABELS
    )

    result["display_value"] = result[metric].map(
        lambda value: f"{format_number(value, 2)} ms"
    )

    metric_label = (
        "Temps moyen"
        if metric == "Mean_ms"
        else "Temps médian"
    )

    fig = px.bar(
        result,
        x="Moteur",
        y=metric,
        color="Moteur",
        text="display_value",
        color_discrete_map=DISPLAY_ENGINE_COLORS,
        category_orders={
            "Moteur": ENGINE_ORDER
        },
        title="Comparaison des temps d'exécution",
        labels={
            metric: metric_label,
        },
        custom_data=["display_value"],
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "%{x}<br>"
            "%{customdata[0]}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(showlegend=False)

    fig.update_yaxes(
        ticksuffix=" ms",
        range=[0, result[metric].max() * 1.20],
    )

    return style_chart(fig, height=380)


# ==================================================
# 3. Evolution selon le volume
# ==================================================

def scalability_chart(
    df,
    metric="Mean_ms",
    logarithmic=False,
):

    result = df.sort_values("Volume").copy()

    result["Moteur"] = result["Engine"].map(
        ENGINE_LABELS
    )

    result["Volume affiché"] = result["Volume"].map(
        VOLUME_LABELS
    )

    result["display_value"] = result[metric].map(
        lambda value: f"{format_number(value, 2)} ms"
    )

    metric_label = (
        "Temps moyen"
        if metric == "Mean_ms"
        else "Temps médian"
    )

    fig = px.line(
        result,
        x="Volume",
        y=metric,
        color="Moteur",
        markers=True,
        color_discrete_map=DISPLAY_ENGINE_COLORS,
        category_orders={
            "Moteur": ENGINE_ORDER
        },
        title="Évolution des temps selon le volume",
        labels={
            "Volume": "Nombre de crédits",
            metric: metric_label,
        },
        custom_data=[
            "Volume affiché",
            "display_value",
        ],
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=9),
        hovertemplate=(
            "Volume : %{customdata[0]}<br>"
            "Temps : %{customdata[1]}"
            "<extra>%{fullData.name}</extra>"
        ),
    )

    fig.update_xaxes(
        type="log",
        tickmode="array",
        tickvals=VOLUMES,
        ticktext=[
            VOLUME_LABELS[v]
            for v in VOLUMES
        ],
    )

    fig.update_yaxes(
        type="log" if logarithmic else "linear",
        ticksuffix=" ms",
    )

    if not logarithmic:
        fig.update_yaxes(rangemode="tozero")

    return style_chart(fig, height=420)


# ==================================================
# 4. Distribution des temps
# ==================================================

def execution_distribution_chart(
    df,
    logarithmic=False,
):

    result = df.copy()

    result["Moteur"] = result["Engine"].map(
        ENGINE_LABELS
    )

    fig = px.box(
        result,
        x="Moteur",
        y="Time_ms",
        color="Moteur",
        points="all",
        color_discrete_map=DISPLAY_ENGINE_COLORS,
        category_orders={
            "Moteur": ENGINE_ORDER
        },
        title="Distribution des temps d'exécution",
        labels={
            "Time_ms": "Temps d'exécution",
        },
    )

    fig.update_traces(
        jitter=0.25,
        marker=dict(size=5, opacity=0.65),
    )

    fig.update_layout(showlegend=False)

    fig.update_yaxes(
        type="log" if logarithmic else "linear",
        ticksuffix=" ms",
    )

    return style_chart(fig, height=400)


# ==================================================
# 5. Facteur d'acceleration de SSAS
# ==================================================

def speedup_chart(df):

    result = df[
        df["Target"] == "SSAS"
    ].sort_values("Volume").copy()

    result["Référence"] = result["Baseline"].map(
        ENGINE_LABELS
    )

    result["Volume affiché"] = result["Volume"].map(
        VOLUME_LABELS
    )

    result["display_value"] = result["Speedup"].map(
        lambda value: f"{format_number(value, 2)}×"
    )

    fig = px.bar(
        result,
        x="Volume affiché",
        y="Speedup",
        color="Référence",
        barmode="group",
        text="display_value",
        color_discrete_map=DISPLAY_ENGINE_COLORS,
        category_orders={
            "Volume affiché": [
                VOLUME_LABELS[v]
                for v in VOLUMES
            ],
            "Référence": ["SQL OLTP", "SQL DW"],
        },
        title="Facteur d'accélération de SSAS",
        labels={
            "Volume affiché": "Nombre de crédits",
            "Speedup": "Facteur d'accélération",
        },
        custom_data=["display_value"],
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "Volume : %{x}<br>"
            "Accélération : %{customdata[0]}"
            "<extra>%{fullData.name}</extra>"
        ),
    )

    fig.add_hline(
        y=1,
        line_dash="dash",
        line_color="#94A3B8",
        annotation_text="Performances identiques",
    )

    fig.update_yaxes(
        ticksuffix="×",
        range=[
            0,
            max(1, result["Speedup"].max()) * 1.20,
        ],
    )

    return style_chart(fig, height=420)


# ==================================================
# 6. Gains de performance
# ==================================================

def performance_gain_chart(df):

    result = df.copy()

    result["Comparaison"] = (
        result["Baseline"].map(ENGINE_LABELS)
        + " → "
        + result["Target"].map(ENGINE_LABELS)
    )

    result["display_value"] = result["Gain_pct"].map(
        lambda value: f"{format_number(value, 2)} %"
    )

    colors = [
        "#10B981" if value >= 0 else "#EF4444"
        for value in result["Gain_pct"]
    ]

    fig = go.Figure(
        go.Bar(
            x=result["Comparaison"],
            y=result["Gain_pct"],
            marker_color=colors,
            text=result["display_value"],
            textposition="outside",
            cliponaxis=False,
            customdata=result["display_value"],
            hovertemplate=(
                "%{x}<br>"
                "Gain : %{customdata}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title="Gains de performance entre moteurs",
        xaxis_title="Comparaison",
        yaxis_title="Gain de performance",
        showlegend=False,
    )

    fig.add_hline(
        y=0,
        line_color="#94A3B8",
        line_dash="dash",
    )

    fig.update_yaxes(
        ticksuffix=" %",
        range=[
            min(0, result["Gain_pct"].min()) - 10,
            max(0, result["Gain_pct"].max()) + 15,
        ],
    )

    return style_chart(fig, height=400)


# ==================================================
# 7. Effet du cache
# ==================================================

def cache_effect_chart(df):

    result = df.copy()

    result["Moteur"] = result["Engine"].map(
        ENGINE_LABELS
    )

    result = result.set_index("Engine").reindex(
        ENGINES
    ).dropna(subset=["Warm_Mean_ms"])

    fig = go.Figure()

    for column, cache in [
        ("Warm_Mean_ms", "Warm"),
        ("Cold_Mean_ms", "Cold"),
    ]:

        values = result[column]

        fig.add_trace(
            go.Bar(
                x=result["Moteur"],
                y=values,
                name=CACHE_LABELS[cache],
                marker_color=CACHE_COLORS[cache],
                text=[
                    f"{format_number(v, 2)} ms"
                    for v in values
                ],
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "%{x}<br>"
                    "%{text}"
                    "<extra>%{fullData.name}</extra>"
                ),
            )
        )

    maximum = result[
        ["Warm_Mean_ms", "Cold_Mean_ms"]
    ].max().max()

    fig.update_layout(
        title="Influence du cache sur les performances",
        barmode="group",
        xaxis_title="Moteur",
        yaxis_title="Temps moyen d'exécution",
    )

    fig.update_yaxes(
        ticksuffix=" ms",
        range=[0, maximum * 1.20],
    )

    return style_chart(fig, height=400)
