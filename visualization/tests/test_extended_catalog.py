
from config.settings import SSAS_CUBE
from services.ssas_connection import execute_mdx


TARGET_DIMENSIONS = [
    "[Dim_Client]",
    "[Dim_Credit]",
    "[Dim_FinancialProfile]",
    "[Dim_Prediction]",
]


# ==================================================
# 1. Récupération des attributs et niveaux
# ==================================================

print("=" * 70)
print("CATALOGUE ETENDU - ATTRIBUTS OLAP")
print("=" * 70)

levels_query = f"""
SELECT *
FROM $SYSTEM.MDSCHEMA_LEVELS
WHERE CUBE_NAME = '{SSAS_CUBE}'
"""

levels = execute_mdx(levels_query)

levels["LEVEL_NUMBER"] = (
    levels["LEVEL_NUMBER"].astype(int)
)


for dimension in TARGET_DIMENSIONS:

    print("\n" + "=" * 70)
    print(dimension)
    print("=" * 70)

    selected = levels[
        (
            levels["DIMENSION_UNIQUE_NAME"]
            == dimension
        )
        &
        (
            levels["LEVEL_NUMBER"] > 0
        )
    ].copy()

    if selected.empty:

        print("Aucun niveau trouve")
        continue

    selected = selected.sort_values(
        [
            "HIERARCHY_UNIQUE_NAME",
            "LEVEL_NUMBER",
        ]
    )

    columns = [
        "HIERARCHY_UNIQUE_NAME",
        "LEVEL_NAME",
        "LEVEL_UNIQUE_NAME",
        "LEVEL_CARDINALITY",
    ]

    print(
        selected[columns].to_string(
            index=False
        )
    )

    print(
        "\nNombre de niveaux :",
        len(selected),
    )


# ==================================================
# 2. Récupération des mesures
# ==================================================

print("\n" + "=" * 70)
print("CATALOGUE ETENDU - MESURES")
print("=" * 70)

measures_query = f"""
SELECT *
FROM $SYSTEM.MDSCHEMA_MEASURES
WHERE CUBE_NAME = '{SSAS_CUBE}'
"""

measures = execute_mdx(measures_query)

columns = [
    "MEASURE_NAME",
    "MEASURE_UNIQUE_NAME",
    "MEASURE_AGGREGATOR",
    "MEASURE_IS_VISIBLE",
]

available_columns = [
    column
    for column in columns
    if column in measures.columns
]

print(
    measures[available_columns].to_string(
        index=False
    )
)

print(
    "\nNombre de mesures :",
    len(measures),
)

print("\n" + "=" * 70)
print("FIN DE LA RECUPERATION DES METADONNEES")
print("=" * 70)
