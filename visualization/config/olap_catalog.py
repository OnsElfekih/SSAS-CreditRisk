
# ==================================================
# 1. Catalogue des attributs OLAP
# ==================================================

def attribute(label, dimension, name):

    hierarchy = f"[{dimension}].[{name}]"

    return {
        "label": label,
        "dimension": dimension,
        "hierarchy": hierarchy,
        "level": f"{hierarchy}.[{name}]",
    }


DIMENSIONS = {

    # Dimension Client

    "age": attribute(
        "Tranche d'âge",
        "Dim_Client",
        "Age Band",
    ),

    "sex": attribute(
        "Sexe",
        "Dim_Client",
        "Sex",
    ),

    "employment": attribute(
        "Situation professionnelle",
        "Dim_Client",
        "Employment",
    ),

    "job": attribute(
        "Profession",
        "Dim_Client",
        "Job",
    ),

    "housing": attribute(
        "Logement",
        "Dim_Client",
        "Housing",
    ),

    # Dimension Crédit

    "duration": attribute(
        "Durée du crédit",
        "Dim_Credit",
        "Duration Group",
    ),

    "purpose": attribute(
        "Catégorie du crédit",
        "Dim_Credit",
        "Purpose Category",
    ),

    "amount": attribute(
        "Groupe de montant",
        "Dim_Credit",
        "Amount Group",
    ),

    # Dimension Profil financier

    "checking": attribute(
        "Statut du compte courant",
        "Dim_FinancialProfile",
        "Checking Status",
    ),

    "savings": attribute(
        "Statut de l'épargne",
        "Dim_FinancialProfile",
        "Savings Status",
    ),

    "credit_history": attribute(
        "Historique de crédit",
        "Dim_FinancialProfile",
        "Credit History",
    ),

    "existing_credits": attribute(
        "Crédits existants",
        "Dim_FinancialProfile",
        "Existing Credits",
    ),

    # Dimension Prédiction

    "risk_level": attribute(
        "Niveau de risque",
        "Dim_Prediction",
        "Risk Level",
    ),

    "actual_label": attribute(
        "Classe réelle",
        "Dim_Prediction",
        "Actual Label",
    ),

    "predicted_label": attribute(
        "Classe prédite",
        "Dim_Prediction",
        "Predicted Label",
    ),

    "outcome": attribute(
        "Résultat de la prédiction",
        "Dim_Prediction",
        "Outcome",
    ),

    "dataset_split": attribute(
        "Partition des données",
        "Dim_Prediction",
        "Dataset Split",
    ),
}


DIMENSION_GROUPS = {

    "Client": [
        "age",
        "sex",
        "employment",
        "job",
        "housing",
    ],

    "Crédit": [
        "duration",
        "purpose",
        "amount",
    ],

    "Profil financier": [
        "checking",
        "savings",
        "credit_history",
        "existing_credits",
    ],

    "Prédiction": [
        "risk_level",
        "actual_label",
        "predicted_label",
        "outcome",
        "dataset_split",
    ],
}


# ==================================================
# 2. Catalogue des mesures
# ==================================================

def measure(label, name, value_format):

    return {
        "label": label,
        "mdx": f"[Measures].[{name}]",
        "format": value_format,
    }


MEASURES = {

    # Mesures d'analyse du crédit

    "credit_count": measure(
        "Nombre de crédits",
        "Credit Count",
        "integer",
    ),

    "credit_amount": measure(
        "Montant total des crédits",
        "Credit Amount",
        "amount",
    ),

    "actual_risk": measure(
        "Nombre de crédits Bad réels",
        "Actual Risk",
        "integer",
    ),

    "predicted_risk": measure(
        "Nombre de crédits Bad prédits",
        "Predicted Risk",
        "integer",
    ),

    "actual_rate": measure(
        "Taux de risque réel",
        "Taux Bad Reel",
        "percent",
    ),

    "predicted_rate": measure(
        "Taux de risque prédit",
        "Taux Bad Predit",
        "percent",
    ),

    "average_amount": measure(
        "Montant moyen",
        "Montant Moyen",
        "amount",
    ),

    "average_duration": measure(
        "Durée moyenne",
        "Duree Moyenne",
        "duration",
    ),

    "average_probability": measure(
        "Probabilité moyenne de risque",
        "Probabilite Moyenne",
        "percent",
    ),

    # Mesures d'évaluation du modèle

    "tp": measure(
        "Vrais positifs (TP)",
        "TP",
        "integer",
    ),

    "tn": measure(
        "Vrais négatifs (TN)",
        "TN",
        "integer",
    ),

    "fp": measure(
        "Faux positifs (FP)",
        "FP",
        "integer",
    ),

    "fn": measure(
        "Faux négatifs (FN)",
        "FN",
        "integer",
    ),

    "accuracy": measure(
        "Exactitude (Accuracy)",
        "Accuracy",
        "percent",
    ),

    "precision": measure(
        "Précision",
        "Precision",
        "percent",
    ),

    "recall": measure(
        "Rappel",
        "Recall",
        "percent",
    ),

    "f1_score": measure(
        "Score F1",
        "F1 Score",
        "percent",
    ),

    "error_cost": measure(
        "Coût total des erreurs",
        "Error Cost",
        "number",
    ),

    "average_cost": measure(
        "Coût moyen des erreurs",
        "Cout Moyen",
        "number",
    ),
}


MEASURE_GROUPS = {

    "Analyse du crédit": [
        "credit_count",
        "credit_amount",
        "actual_risk",
        "predicted_risk",
        "actual_rate",
        "predicted_rate",
        "average_amount",
        "average_duration",
        "average_probability",
    ],

    "Évaluation du modèle": [
        "tp",
        "tn",
        "fp",
        "fn",
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "error_cost",
        "average_cost",
    ],
}


# ==================================================
# 3. Hiérarchies utilisateur
# ==================================================

def hierarchy(label, mdx, levels):

    return {
        "label": label,
        "mdx": mdx,
        "levels": [
            {
                "label": level_label,
                "mdx": f"{mdx}.[{level_name}]",
            }
            for level_label, level_name in levels
        ],
    }


HIERARCHIES = {

    "age": hierarchy(
        "Hiérarchie des âges",
        "[Dim_Client].[Hiérarchie Age]",
        [
            ("Tous les clients", "(All)"),
            ("Groupe d'âge", "Age Group"),
            ("Tranche d'âge", "Age Band"),
            ("Âge exact", "Age"),
        ],
    ),

    "duration": hierarchy(
        "Hiérarchie des durées",
        "[Dim_Credit].[Hiérarchie Durée]",
        [
            ("Toutes les durées", "(All)"),
            ("Groupe de durée", "Duration Group"),
            ("Tranche de durée", "Duration Band"),
        ],
    ),

    "purpose": hierarchy(
        "Hiérarchie des objets du crédit",
        "[Dim_Credit].[Hiérarchie Objet]",
        [
            ("Tous les objets", "(All)"),
            ("Catégorie du crédit", "Purpose Category"),
            ("Objet du crédit", "Purpose"),
        ],
    ),
}
