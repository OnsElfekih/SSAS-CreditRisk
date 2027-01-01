
from config.settings import SSAS_CUBE
from services.ssas_connection import execute_mdx


# ==================================================
# 1. Vérification des mesures
# ==================================================

MEASURES_QUERY = f"""
SELECT
    MEASURE_NAME,
    MEASURE_UNIQUE_NAME,
    MEASURE_IS_VISIBLE
FROM $SYSTEM.MDSCHEMA_MEASURES
WHERE CUBE_NAME = '{SSAS_CUBE}'
"""

print("=" * 70)
print("MESURES DISPONIBLES DANS LE CUBE")
print("=" * 70)

measures = execute_mdx(MEASURES_QUERY)

columns = [
    "MEASURE_NAME",
    "MEASURE_UNIQUE_NAME",
    "MEASURE_IS_VISIBLE",
]

print(measures[columns].to_string(index=False))


# ==================================================
# 2. Vérification des membres Dataset Split
# ==================================================

SPLIT_QUERY = f"""
SELECT
    {{[Measures].[Credit Count]}} ON COLUMNS,

    NON EMPTY
    [Dim_Prediction].[Dataset Split].[Dataset Split].Members

    DIMENSION PROPERTIES
        MEMBER_CAPTION,
        MEMBER_UNIQUE_NAME

    ON ROWS

FROM [{SSAS_CUBE}]
"""

print("\n" + "=" * 70)
print("MEMBRES DE DATASET SPLIT")
print("=" * 70)

splits = execute_mdx(SPLIT_QUERY)

print(splits.to_string(index=False))


# ==================================================
# 3. Vérification des versions du modèle
# ==================================================

VERSION_QUERY = f"""
SELECT
    {{[Measures].[Credit Count]}} ON COLUMNS,

    NON EMPTY
    [Dim_Prediction].[Model Version].[Model Version].Members

    DIMENSION PROPERTIES
        MEMBER_CAPTION,
        MEMBER_UNIQUE_NAME

    ON ROWS

FROM [{SSAS_CUBE}]
"""

print("\n" + "=" * 70)
print("VERSIONS DU MODELE")
print("=" * 70)

versions = execute_mdx(VERSION_QUERY)

print(versions.to_string(index=False))

print("\n" + "=" * 70)
print("VERIFICATION TERMINEE")
print("=" * 70)
