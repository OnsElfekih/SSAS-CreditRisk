from config.settings import SSAS_CUBE
from services.ssas_connection import execute_mdx


def main():

    query = f"""
    DRILLTHROUGH MAXROWS 2000
    SELECT
        {{[Measures].[Credit Count]}} ON COLUMNS
    FROM [{SSAS_CUBE}]
    RETURN
        [$Dim_Client].[Client SK],
        [$Dim_Client].[Age Band],
        [$Dim_Client].[Sex],
        [$Dim_Credit].[Duration Group],
        [$Dim_FinancialProfile].[Checking Status],
        [$Dim_Prediction].[Dataset Split]
    """

    print("=" * 70)
    print("TEST DE SYNTAXE DRILLTHROUGH")
    print("=" * 70)

    df = execute_mdx(query)

    print(f"\nNombre de lignes : {len(df)}")
    print(f"Nombre de colonnes : {len(df.columns)}")

    print("\nColonnes disponibles :")

    for column in df.columns:
        print(column)

    print("\nApercu des donnees :")
    print(df.head(5).to_string(index=False))

    print("\nValeurs manquantes :")
    print(df.isna().sum().to_string())

    assert len(df) == 1000
    assert len(df.columns) == 6

    print("\nSUCCES : syntaxe valide.")


if __name__ == "__main__":
    main()