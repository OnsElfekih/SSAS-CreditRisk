
MEMBER_TRANSLATIONS = {

    "employment": {
        "<1": "Moins d'un an",
        "1<=X<4": "De 1 à moins de 4 ans",
        "4<=X<7": "De 4 à moins de 7 ans",
        ">=7": "7 ans et plus",
        "unemployed": "Sans emploi",
    },

    "job": {
        "high qualif/self emp/mgmt":
            "Cadre, indépendant ou hautement qualifié",
        "skilled":
            "Travailleur qualifié",
        "unemp/unskilled non res":
            "Sans emploi ou non qualifié non-résident",
        "unskilled resident":
            "Travailleur non qualifié résident",
    },

    "housing": {
        "for free": "Logement gratuit",
        "own": "Propriétaire",
        "rent": "Locataire",
    },

    "checking": {
        "<0": "Solde négatif",
        "0<=X<200": "De 0 à moins de 200 DM",
        ">=200": "200 DM et plus",
        "no checking": "Sans compte courant",
    },

    "savings": {
        "<100": "Moins de 100 DM",
        "100<=X<500": "De 100 à moins de 500 DM",
        "500<=X<1000": "De 500 à moins de 1 000 DM",
        ">=1000": "1 000 DM et plus",
        "no known savings": "Épargne inconnue ou inexistante",
    },

    "credit_history": {
        "all paid":
            "Tous les crédits remboursés",
        "critical/other existing credit":
            "Compte critique ou autres crédits existants",
        "delayed previously":
            "Retards de remboursement antérieurs",
        "existing paid":
            "Crédits existants remboursés à temps",
        "no credits/all paid":
            "Aucun crédit ou tous remboursés",
    },

    "amount": {
        "<1000": "Moins de 1 000 DM",
        "1000-2499": "1 000 à 2 499 DM",
        "2500-4999": "2 500 à 4 999 DM",
        "5000-9999": "5 000 à 9 999 DM",
        "10000+": "10 000 DM et plus",
    },

    "actual_label": {
        "good": "Faible risque (Good)",
        "bad": "Risque élevé (Bad)",
    },

    "predicted_label": {
        "good": "Faible risque (Good)",
        "bad": "Risque élevé (Bad)",
    },

    "outcome": {
        "TP": "Vrai positif (TP)",
        "TN": "Vrai négatif (TN)",
        "FP": "Faux positif (FP)",
        "FN": "Faux négatif (FN)",
    },

    "dataset_split": {
        "train": "Entraînement",
        "test": "Test",
    },
}


def translate_member(dimension_key, value):

    value = str(value)

    return MEMBER_TRANSLATIONS.get(
        dimension_key, {}
    ).get(value, value)
