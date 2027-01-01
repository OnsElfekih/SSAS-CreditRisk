
from config.olap_catalog import (
    DIMENSIONS,
    MEASURES,
    HIERARCHIES,
)

from queries.olap import build_members_query
from services.ssas_connection import execute_mdx


success = 0

print("=" * 70)
print("VALIDATION DU CATALOGUE OLAP")
print("=" * 70)

print("Attributs :", len(DIMENSIONS))
print("Mesures :", len(MEASURES))
print("Hierarchies :", len(HIERARCHIES))


for key, dimension in DIMENSIONS.items():

    print("\n" + "=" * 70)
    print(dimension["label"])
    print("=" * 70)

    try:
        query = build_members_query(key)

        df = execute_mdx(query)

        print("Nombre de lignes :", len(df))
        print("Colonnes :", df.columns.tolist())

        print(df.to_string(index=False))

        if df.empty:
            print("ECHEC : resultat vide")
        else:
            print("SUCCES")
            success += 1

    except Exception as error:
        print("ECHEC :", error)


print("\n" + "=" * 70)
print(f"Validation : {success}/{len(DIMENSIONS)}")
print("=" * 70)
