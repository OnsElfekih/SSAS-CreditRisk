
import pandas as pd
import plotly.graph_objects as go

from services.charts import style_chart
from services.formatting import (
    format_number,
    format_percent,
)


# ==================================================
# 1. Couleurs
# ==================================================

COLORS = {
    "correct": "#10B981",
    "incorrect": "#EF4444",
    "train": "#64748B",
    "test": "#3B82F6",
    "accuracy": "#3B82F6",
    "precision": "#F59E0B",
    "recall": "#10B981",
    "f1_score": "#A78BFA",
    "fp": "#F59E0B",
    "fn": "#EF4444",
    "error_cost": "#EF4444",
    "average_cost": "#A78BFA",
}


METRIC_LABELS = {
    "accuracy": "Exactitude",
    "precision": "Précision",
    "recall": "Rappel",
    "f1_score": "F1-Score",
}


# ==================================================
# 2. Répartition Train / Test
# ==================================================

def dataset_split_chart(df):

    counts = df.set_index(
        "dataset_split"
    )["credit_count"]

    fig = go.Figure(
        go.Pie(
            labels=[
                "Entraînement",
                "Test",
            ],
            values=[
                counts.get("train", 0),
                counts.get("test", 0),
            ],
            hole=0.70,
            sort=False,
            marker=dict(
                colors=[
                    COLORS["train"],
                    COLORS["test"],
                ]
            ),
            textinfo="percent",
            hovertemplate=(
                "%{label}<br>"
                "%{value} crédits<br>"
                "%{percent}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_annotation(
        text=format_number(counts.sum()),
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=26),
    )

    fig.update_layout(
        title="Répartition des données"
    )

    return style_chart(fig, height=350)


# ==================================================
# 3. Matrice de confusion
# ==================================================

def confusion_matrix_chart(row):

    values = [
        [int(row["tn"]), int(row["fp"])],
        [int(row["fn"]), int(row["tp"])],
    ]

    labels = [
        ["Vrais négatifs", "Faux positifs"],
        ["Faux négatifs", "Vrais positifs"],
    ]

    fig = go.Figure(
        go.Heatmap(
            z=[
                [1, 0],
                [0, 1],
            ],
            x=[
                "Good — Faible risque",
                "Bad — Risque élevé",
            ],
            y=[
                "Good — Faible risque",
                "Bad — Risque élevé",
            ],
text=[
    [
        f"{values[i][j]}<br>{labels[i][j]}"
        for j in range(2)
    ]
    for i in range(2)
],
customdata=values,
texttemplate="%{text}",
            textfont=dict(
                size=17,
                color="white",
            ),
            colorscale=[
                [0, "#991B1B"],
                [0.5, "#991B1B"],
                [0.5, "#166534"],
                [1, "#166534"],
            ],
            zmin=0,
            zmax=1,
            showscale=False,
            xgap=5,
            ygap=5,
hovertemplate=(
    "%{text}<extra></extra>"
),
        )
    )

    fig.update_xaxes(
        title="Classe prédite",
        side="bottom",
    )

    fig.update_yaxes(
        title="Classe réelle",
        autorange="reversed",
    )

    fig.update_layout(
        title="Matrice de confusion"
    )

    return style_chart(fig, height=350)


# ==================================================
# 4. Performances par segment
# ==================================================

def segment_performance_chart(
    df,
    dimension_label,
    metric_keys,
):

    fig = go.Figure()

    for key in metric_keys:

        values = df[key].astype(float)

        display_values = [
            format_percent(value, 1)
            if pd.notna(value)
            else "N/D"
            for value in values
        ]

        fig.add_trace(
            go.Bar(
                name=METRIC_LABELS[key],
                x=df["segment"],
                y=values * 100,
                marker_color=COLORS[key],
                text=display_values,
                textposition="auto",
                customdata=df["credit_count"],
                hovertemplate=(
                    "%{x}<br>"
                    + METRIC_LABELS[key]
                    + " : %{y:.2f} %<br>"
                    "Effectif : %{customdata}"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title="Performances par segment",
        barmode="group",
    )

    fig.update_xaxes(
        title=dimension_label,
        type="category",
    )

    fig.update_yaxes(
        title="Performance",
        ticksuffix=" %",
        range=[0, 100],
    )

    return style_chart(fig, height=430)


# ==================================================
# 5. Répartition des erreurs
# ==================================================

def segment_errors_chart(df, dimension_label):

    fig = go.Figure()

    for key, label in [
        ("fp", "Faux positifs"),
        ("fn", "Faux négatifs"),
    ]:

        fig.add_trace(
            go.Bar(
                name=label,
                x=df["segment"],
                y=df[key],
                marker_color=COLORS[key],
                text=df[key],
                textposition="auto",
                customdata=df["credit_count"],
                hovertemplate=(
                    "%{x}<br>"
                    + label
                    + " : %{y}<br>"
                    "Effectif : %{customdata}"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title="Répartition des erreurs",
        barmode="group",
    )

    fig.update_xaxes(
        title=dimension_label,
        type="category",
    )

    fig.update_yaxes(
        title="Nombre d'erreurs"
    )

    return style_chart(fig, height=430)


# ==================================================
# 6. Coût des erreurs
# ==================================================

def segment_cost_chart(
    df,
    dimension_label,
    normalized=False,
):

    key = (
        "average_cost"
        if normalized
        else "error_cost"
    )

    label = (
        "Coût moyen par crédit"
        if normalized
        else "Coût total des erreurs"
    )

    decimals = 2 if normalized else 0

    display_values = [
        format_number(value, decimals)
        if pd.notna(value)
        else "N/D"
        for value in df[key]
    ]

    fig = go.Figure(
        go.Bar(
            x=df["segment"],
            y=df[key],
            marker_color=COLORS[key],
            text=display_values,
            textposition="auto",
            customdata=df["credit_count"],
            hovertemplate=(
                "%{x}<br>"
                + label
                + " : %{text}<br>"
                "Effectif : %{customdata}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(title=label)

    fig.update_xaxes(
        title=dimension_label,
        type="category",
    )

    fig.update_yaxes(
        title=label
    )

    return style_chart(fig, height=400)
