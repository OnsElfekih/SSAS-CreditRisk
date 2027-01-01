from config.settings import SSAS_CUBE
from services.ssas_connection import execute_mdx


def main():

    query = f"""
    DRILLTHROUGH MAXROWS 2000
    SELECT
        {{[Measures].[Credit Count]}} ON COLUMNS
    FROM [{SSAS_CUBE}]
    """

    print("=" * 70)
    print("TEST D'EXTRACTION DETAILLEE DU CUBE SSAS")
    print("=" * 70)

    df = execute_mdx(query)

    print("\nDimensions du resultat :")
    print(f"Nombre de lignes   : {len(df)}")
    print(f"Nombre de colonnes : {len(df.columns)}")

    print("\nColonnes disponibles :")

    for index, column in enumerate(df.columns, start=1):
        print(f"{index:02d}. {column}")

    print("\nApercu des donnees :")
    print(df.head(3).to_string(index=False))

    print("\nTypes des colonnes :")
    print(df.dtypes.to_string())

    print("\nValeurs manquantes :")
    print(df.isna().sum().to_string())

    if len(df) == 1000:
        print("\nSUCCES : 1000 lignes extraites.")
    else:
        print(
            f"\nATTENTION : {len(df)} lignes "
            "au lieu de 1000."
        )


if __name__ == "__main__":
    main()