
import pandas as pd
import streamlit as st

from config.olap_catalog import DIMENSIONS
from config.translations import translate_member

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

from services.formatting import (
    format_number,
    format_percent,
)


# ==================================================
# 1. En-tête
# ==================================================

st.title("Évaluation du modèle")

st.caption(
    "Analyse des performances et des erreurs "
    "du modèle de prédiction du risque de crédit "
    "à partir des données extraites du cube SSAS."
)

st.divider()


# ==================================================
# 2. Chargement des données
# ==================================================

try:

    with st.spinner(
        "Chargement des résultats d'évaluation..."
    ):

        evaluation = get_model_evaluation()
        splits = get_dataset_split()

except Exception as error:

    st.error(
        "Impossible de récupérer les résultats "
        "d'évaluation depuis le Snapshot."
    )

    st.caption(str(error))

    st.stop()


if evaluation.empty or splits.empty:

    st.warning(
        "Aucune donnée d'évaluation disponible."
    )

    st.stop()


row = evaluation.iloc[0]


# ==================================================
# 3. Informations sur le modèle
# ==================================================

st.subheader("Informations sur le modèle")

with st.container(border=True):

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Version du modèle",
        "12",
    )

    col2.metric(
        "Seuil de décision",
        "0,3182",
    )

    col3.metric(
        "Périmètre",
        "Jeu de test",
    )

    col4.metric(
        "Crédits évalués",
        format_number(row["credit_count"]),
    )

    st.caption(
        "La classe Bad représente la classe positive. "
        "Les performances sont évaluées uniquement "
        "sur les données de test."
    )


st.divider()


# ==================================================
# 4. Indicateurs de classification
# ==================================================

st.subheader("Indicateurs de classification")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Exactitude",
    format_evaluation_value(
        row["accuracy"], "accuracy"
    ),
    border=True,
    help="Proportion de prédictions correctes.",
)

col2.metric(
    "Précision",
    format_evaluation_value(
        row["precision"], "precision"
    ),
    border=True,
    help="Proportion de vrais Bad parmi les Bad prédits.",
)

col3.metric(
    "Rappel",
    format_evaluation_value(
        row["recall"], "recall"
    ),
    border=True,
    help="Proportion de crédits Bad correctement détectés.",
)

col4.metric(
    "F1-Score",
    format_evaluation_value(
        row["f1_score"], "f1_score"
    ),
    border=True,
    help="Moyenne harmonique de la précision et du rappel.",
)


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Prédictions correctes",
    format_number(row["correct_prediction"]),
    border=True,
)

col2.metric(
    "Prédictions incorrectes",
    format_number(row["fp"] + row["fn"]),
    border=True,
)

col3.metric(
    "Coût total des erreurs",
    format_number(row["error_cost"]),
    border=True,
)

col4.metric(
    "Coût moyen par crédit",
    format_evaluation_value(
        row["average_cost"], "average_cost"
    ),
    border=True,
)

st.caption(
    "Fonction de coût : 5 × faux négatifs "
    "+ faux positifs. Les coûts sont exprimés "
    "en unités de pénalité."
)


st.divider()


# ==================================================
# 5. Matrice de confusion et répartition
# ==================================================

st.subheader("Résultats de classification")

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.plotly_chart(
            confusion_matrix_chart(row),
            width="stretch",
        )

with col2:

    with st.container(border=True):

        st.plotly_chart(
            dataset_split_chart(splits),
            width="stretch",
        )


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Vrais positifs",
    format_number(row["tp"]),
    border=True,
)

col2.metric(
    "Vrais négatifs",
    format_number(row["tn"]),
    border=True,
)

col3.metric(
    "Faux positifs",
    format_number(row["fp"]),
    border=True,
)

col4.metric(
    "Faux négatifs",
    format_number(row["fn"]),
    border=True,
)

st.caption(
    "Un faux positif correspond à un crédit Good "
    "classé Bad. Un faux négatif correspond à un "
    "crédit Bad classé Good."
)


st.divider()


# ==================================================
# 6. Analyse multidimensionnelle
# ==================================================

st.subheader(
    "Analyse multidimensionnelle des performances"
)

st.caption(
    "Comparez les performances du modèle et "
    "la répartition de ses erreurs selon "
    "les attributs du cube."
)


available_dimensions = {
    key: dimension
    for key, dimension in DIMENSIONS.items()
    if dimension["dimension"] in [
        "Dim_Client",
        "Dim_Credit",
        "Dim_FinancialProfile",
    ]
}


PERFORMANCE_METRICS = {
    "accuracy": "Exactitude",
    "precision": "Précision",
    "recall": "Rappel",
    "f1_score": "F1-Score",
}


with st.container(border=True):

    st.markdown("**Configuration de l'analyse**")

    col1, col2 = st.columns(2)

    with col1:

        dimension_key = st.selectbox(
            "Attribut à analyser",
            options=list(
                available_dimensions.keys()
            ),
            format_func=lambda key: (
                available_dimensions[key]["label"]
            ),
            key="evaluation_dimension",
        )

    with col2:

        selected_metrics = st.multiselect(
            "Indicateurs à comparer",
            options=list(
                PERFORMANCE_METRICS.keys()
            ),
            default=[
                "accuracy",
                "recall",
                "f1_score",
            ],
            format_func=lambda key: (
                PERFORMANCE_METRICS[key]
            ),
            placeholder="Sélectionnez les indicateurs",
            key="evaluation_metrics",
        )


dimension_label = available_dimensions[
    dimension_key
]["label"]


# ==================================================
# 7. Chargement des résultats par segment
# ==================================================

try:

    with st.spinner(
        "Analyse des performances par segment..."
    ):

        segments = prepare_segment_metrics(
            get_segment_evaluation(
                dimension_key
            )
        )

except Exception as error:

    st.error(
        "Impossible de récupérer les résultats "
        "par segment."
    )

    st.caption(str(error))

    st.stop()


if segments.empty:

    st.warning(
        "Aucun segment disponible pour cet attribut."
    )

    st.stop()


# ==================================================
# 8. Traduction des segments
# ==================================================

# Les identifiants MDX restent inchangés.
# Seuls les libellés affichés sont concernés.

segments = segments.copy()

segments["segment"] = segments["segment"].map(
    lambda value: translate_member(
        dimension_key,
        value,
    )
)

# ==================================================
# 9. Synthèse de l'analyse
# ==================================================

col1, col2, col3 = st.columns(3)

col1.metric(
    "Segments analysés",
    format_number(len(segments)),
    border=True,
)

col2.metric(
    "Crédits évalués",
    format_number(
        segments["credit_count"].sum()
    ),
    border=True,
)

col3.metric(
    "Coût total des erreurs",
    format_number(
        segments["error_cost"].sum()
    ),
    border=True,
)


# ==================================================
# 10. Graphique des performances
# ==================================================

with st.container(border=True):

    if selected_metrics:

        st.plotly_chart(
            segment_performance_chart(
                segments,
                dimension_label,
                selected_metrics,
            ),
            width="stretch",
        )

    else:

        st.info(
            "Sélectionnez au moins un indicateur "
            "pour afficher les performances."
        )


# ==================================================
# 11. Graphiques des erreurs et des coûts
# ==================================================

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.plotly_chart(
            segment_errors_chart(
                segments,
                dimension_label,
            ),
            width="stretch",
        )

with col2:

    with st.container(border=True):

        cost_mode = st.radio(
            "Type de coût",
            options=[
                "Coût total",
                "Coût moyen par crédit",
            ],
            horizontal=True,
            key="evaluation_cost_mode",
        )

        st.plotly_chart(
            segment_cost_chart(
                segments,
                dimension_label,
                normalized=(
                    cost_mode
                    == "Coût moyen par crédit"
                ),
            ),
            width="stretch",
        )


# ==================================================
# 12. Tableau analytique
# ==================================================

with st.container(border=True):

    st.subheader("Tableau analytique")

    table = prepare_segment_table(
        segments,
        dimension_label,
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

    st.dataframe(
        table,
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "N/D : indicateur non défini lorsque "
        "son dénominateur est nul."
    )


# ==================================================
# 13. Principales observations
# ==================================================

st.subheader("Principales observations")

col1, col2, col3 = st.columns(3)


with col1:

    with st.container(border=True):

        st.caption("Exactitude la plus faible")

        valid = segments.dropna(
            subset=["accuracy"]
        )

        if not valid.empty:

            lowest_accuracy = valid.loc[
                valid["accuracy"].idxmin()
            ]

            st.metric(
                str(lowest_accuracy["segment"]),
                format_percent(
                    lowest_accuracy["accuracy"]
                ),
            )

            st.caption(
                format_number(
                    lowest_accuracy["credit_count"]
                )
                + " crédits évalués"
            )

        else:

            st.info("Indicateur non disponible.")


with col2:

    with st.container(border=True):

        st.caption(
            "Plus grand nombre de faux négatifs"
        )

        highest_fn = segments.loc[
            segments["fn"].idxmax()
        ]

        st.metric(
            str(highest_fn["segment"]),
            format_number(highest_fn["fn"]),
        )

        st.caption(
            format_number(
                highest_fn["credit_count"]
            )
            + " crédits évalués"
        )


with col3:

    with st.container(border=True):

        st.caption(
            "Coût moyen le plus élevé"
        )

        valid = segments.dropna(
            subset=["average_cost"]
        )

        if not valid.empty:

            highest_cost = valid.loc[
                valid["average_cost"].idxmax()
            ]

            st.metric(
                str(highest_cost["segment"]),
                format_number(
                    highest_cost["average_cost"],
                    2,
                ),
            )

            st.caption(
                format_number(
                    highest_cost["credit_count"]
                )
                + " crédits évalués"
            )

        else:

            st.info("Indicateur non disponible.")


st.caption(
    "Les comparaisons doivent tenir compte "
    "des effectifs de chaque segment. "
    "Les résultats des petits segments "
    "doivent être interprétés avec prudence."
)

st.divider()

st.caption(
    "Source : données extraites du cube multidimensionnel SSAS — "
    "CreditRisk_Cube | Modèle version 12 | Jeu de test"
)
