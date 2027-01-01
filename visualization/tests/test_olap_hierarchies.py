
from config.settings import SSAS_CUBE
from config.olap_catalog import HIERARCHIES
from services.ssas_connection import execute_mdx


query = f"""
SELECT *
FROM $SYSTEM.MDSCHEMA_LEVELS
WHERE [CUBE_NAME] = '{SSAS_CUBE}'
"""


print("=" * 70)
print("VALIDATION DES HIERARCHIES OLAP")
print("=" * 70)


try:
    df = execute_mdx(query)

    print("\nNombre de lignes :", len(df))

    print("\nColonnes retournees :")
    print(df.columns.tolist())

except Exception as error:
    print("ECHEC :", repr(error))
    raise SystemExit(1)


required_columns = [
    "HIERARCHY_UNIQUE_NAME",
    "LEVEL_NUMBER",
    "LEVEL_NAME",
    "LEVEL_UNIQUE_NAME",
    "LEVEL_CARDINALITY",
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    print("Colonnes manquantes :", missing_columns)
    raise SystemExit(1)


expected_levels = {
    "age": 4,
    "duration": 3,
    "purpose": 3,
}

success = 0


for key, hierarchy in HIERARCHIES.items():

    print("\n" + "=" * 70)
    print(hierarchy["label"])
    print("=" * 70)

    levels = df[
        df["HIERARCHY_UNIQUE_NAME"]
        == hierarchy["mdx"]
    ].copy()

    if levels.empty:
        print("ECHEC : hierarchie introuvable")
        continue

    levels["LEVEL_NUMBER"] = (
        levels["LEVEL_NUMBER"].astype(int)
    )

    levels = levels.sort_values("LEVEL_NUMBER")

    print(
        levels[
            [
                "LEVEL_NUMBER",
                "LEVEL_NAME",
                "LEVEL_UNIQUE_NAME",
                "LEVEL_CARDINALITY",
            ]
        ].to_string(index=False)
    )

    print("\nNombre de niveaux :", len(levels))
    print("Nombre attendu :", expected_levels[key])

    if len(levels) != expected_levels[key]:
        print("ECHEC : nombre de niveaux incorrect")
        continue

    print("SUCCES")
    success += 1


print("\n" + "=" * 70)
print(f"Validation : {success}/{len(HIERARCHIES)}")
print("=" * 70)

if success != len(HIERARCHIES):
    raise SystemExit(1)
