
import pandas as pd
import plotly.express as px

from config.olap_catalog import DIMENSIONS, MEASURES
from config.translations import translate_member

from services.formatting import (
    format_number,
    format_percent,
    format_amount,
)

from services.charts import style_chart


# ==================================================
# 1. Formatage des mesures
# ==================================================

def format_measure(value, measure_key):

    if pd.isna(value):
        return "—"

    value_format = MEASURES[measure_key]["format"]

    if value_format == "integer":
        return format_number(value)

    if value_format == "percent":
        return format_percent(value)

    if value_format == "amount":
        return format_amount(value)

    if value_format == "duration":
        return f"{format_number(value, 2)} mois"

    return format_number(value, 2)


# ==================================================
# 2. Traduction des membres
# ==================================================

def translate_dataframe(df, dimension_keys):

    result = df.copy()

    for key in dimension_keys:

        if key is not None and key in result.columns:

            result[key] = result[key].map(
                lambda value: translate_member(
                    key, value
                )
            )

    return result


# ==================================================
# 3. Tableau analytique
# ==================================================

def prepare_display_table(
    df,
    dimension_keys,
    measure_keys,
):

    result = translate_dataframe(
        df,
        dimension_keys,
    )

    labels = {}

    for key in dimension_keys:

        if key is not None and key in result.columns:

            labels[key] = DIMENSIONS[key]["label"]

    for key in measure_keys:

        if key in result.columns:

            result[key] = result[key].map(
                lambda value: format_measure(
                    value, key
                )
            )

            labels[key] = MEASURES[key]["label"]

    return result.rename(columns=labels)


# ==================================================
# 4. Tableau croisé
# ==================================================

def prepare_display_pivot(
    pivot,
    row_dimension,
    column_dimension,
    measure_key,
):

    result = pivot.copy()

    result.index = [
        translate_member(row_dimension, value)
        for value in result.index
    ]

    result.columns = [
        translate_member(column_dimension, value)
        for value in result.columns
    ]

    result.index.name = DIMENSIONS[
        row_dimension
    ]["label"]

    result.columns.name = DIMENSIONS[
        column_dimension
    ]["label"]

    return result.map(
        lambda value: format_measure(
            value, measure_key
        )
    )


# ==================================================
# 5. Graphique analytique dynamique
# ==================================================

def create_analysis_chart(
    df,
    row_dimension,
    measure_key,
    column_dimension=None,
):

    result = translate_dataframe(
        df,
        [row_dimension, column_dimension],
    )

    result[measure_key] = pd.to_numeric(
        result[measure_key],
        errors="raise",
    )

    result["display_value"] = result[
        measure_key
    ].map(
        lambda value: format_measure(
            value, measure_key
        )
    )

    value_format = MEASURES[
        measure_key
    ]["format"]

    if value_format == "percent":

        result[measure_key] *= 100

    labels = {
        row_dimension:
            DIMENSIONS[row_dimension]["label"],

        measure_key:
            MEASURES[measure_key]["label"],
    }

    if column_dimension is not None:

        labels[column_dimension] = DIMENSIONS[
            column_dimension
        ]["label"]

    fig = px.bar(
        result,
        x=row_dimension,
        y=measure_key,
        color=column_dimension,
        barmode="group",
        text="display_value",
        labels=labels,
        title=MEASURES[measure_key]["label"],
        custom_data=["display_value"],
    )

    fig.update_traces(
        textposition="auto",
        hovertemplate=(
            "%{x}<br>"
            "%{customdata[0]}"
            "<extra></extra>"
        ),
    )

    if value_format == "percent":

        fig.update_yaxes(
            ticksuffix=" %",
            range=[0, 100],
        )

    elif value_format == "amount":

        fig.update_yaxes(
            ticksuffix=" DM",
        )

    elif value_format == "duration":

        fig.update_yaxes(
            ticksuffix=" mois",
        )

    fig.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=list(
            result[row_dimension].unique()
        ),
    )

    return style_chart(fig, height=430)
