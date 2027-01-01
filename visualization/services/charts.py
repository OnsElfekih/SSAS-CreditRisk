
import plotly.express as px
import plotly.graph_objects as go

from services.data_processing import (
    AGE_ORDER,
    DURATION_ORDER,
)

from services.formatting import format_percent


COLORS = {
    "actual": "#3B82F6",
    "predicted": "#F59E0B",
    "good": "#10B981",
    "bad": "#EF4444",
}


def style_chart(fig, height=350):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#E2E8F0",
        ),
        separators=", ",
        height=height,
        margin=dict(
            l=20,
            r=20,
            t=40,
            b=20,
        ),
        legend=dict(
            orientation="h",
            y=-0.18,
        ),
    )

    return fig


def risk_donut(total, bad, title):

    good = total - bad

    fig = go.Figure(
        go.Pie(
            labels=[
                "Faible risque (Good)",
                "Risque élevé (Bad)",
            ],
            values=[good, bad],
            hole=0.72,
            marker=dict(
                colors=[
                    COLORS["good"],
                    COLORS["bad"],
                ]
            ),
            textinfo="percent",
            hovertemplate=(
                "%{label}<br>"
                "Nombre de crédits : %{value}<br>"
                "Proportion : %{percent}"
                "<extra></extra>"
            ),
            sort=False,
        )
    )

    rate = bad / total if total else 0

    fig.add_annotation(
        text=format_percent(rate, 1),
        x=0.5,
        y=0.5,
        font=dict(size=26),
        showarrow=False,
    )

    fig.update_layout(title=title)

    return style_chart(fig, 320)


def risk_comparison(df, dimension, title, order):

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=df[dimension],
            y=df["actual_rate"] * 100,
            name="Risque réel",
            marker_color=COLORS["actual"],
            text=[
                format_percent(v, 1)
                for v in df["actual_rate"]
            ],
            textposition="auto",
            hovertemplate=(
                "%{x}<br>"
                "Risque réel : %{y:.2f} %"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Bar(
            x=df[dimension],
            y=df["predicted_rate"] * 100,
            name="Risque prédit",
            marker_color=COLORS["predicted"],
            text=[
                format_percent(v, 1)
                for v in df["predicted_rate"]
            ],
            textposition="auto",
            hovertemplate=(
                "%{x}<br>"
                "Risque prédit : %{y:.2f} %"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title=title,
        barmode="group",
        yaxis=dict(
            title="Taux de risque",
            ticksuffix=" %",
            range=[0, 100],
        ),
        xaxis=dict(
            categoryorder="array",
            categoryarray=order,
        ),
    )

    return style_chart(fig, 400)


def purpose_chart(df):

    data = df.copy()

    data["risk_percentage"] = (
        data["actual_rate"] * 100
    )

    fig = px.bar(
        data,
        x="credit_count",
        y="purpose_category",
        orientation="h",
        color="risk_percentage",
        color_continuous_scale=[
            "#10B981",
            "#F59E0B",
            "#EF4444",
        ],
        range_color=[0, 100],
        text="credit_count",
        hover_data={
            "credit_amount": ":,.0f",
            "actual_risk": True,
            "actual_rate": ":.2%",
            "risk_percentage": False,
        },
        labels={
            "credit_count": "Nombre de crédits",
            "purpose_category": "Objet du crédit",
            "risk_percentage": "Risque réel (%)",
            "credit_amount": "Montant total (DM)",
            "actual_risk": "Crédits à risque",
            "actual_rate": "Taux de risque réel",
        },
        title="Répartition des crédits par objet",
    )

    fig.update_layout(
        yaxis=dict(
            categoryorder="total ascending"
        )
    )

    return style_chart(fig, 400)


def risk_heatmap(df):

    rates = df.pivot(
        index="age_band",
        columns="duration_group",
        values="actual_rate",
    ).reindex(
        index=AGE_ORDER,
        columns=DURATION_ORDER,
    )

    counts = df.pivot(
        index="age_band",
        columns="duration_group",
        values="credit_count",
    ).reindex(
        index=AGE_ORDER,
        columns=DURATION_ORDER,
    )

    fig = go.Figure(
        go.Heatmap(
            z=rates.to_numpy(dtype=float) * 100,
            x=rates.columns.tolist(),
            y=rates.index.tolist(),
            customdata=counts.to_numpy(dtype=float),
            colorscale=[
                [0, "#10B981"],
                [0.5, "#F59E0B"],
                [1, "#EF4444"],
            ],
            zmin=0,
            zmax=100,
            texttemplate="%{z:.2f} %",
            colorbar=dict(title="Risque (%)"),
            hovertemplate=(
                "Âge : %{y}<br>"
                "Durée : %{x}<br>"
                "Risque réel : %{z:.2f} %<br>"
                "Nombre de crédits : %{customdata:.0f}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title="Risque réel selon l'âge et la durée",
        xaxis_title="Durée du crédit",
        yaxis_title="Tranche d'âge",
        yaxis=dict(autorange="reversed"),
    )

    return style_chart(fig, 400)
