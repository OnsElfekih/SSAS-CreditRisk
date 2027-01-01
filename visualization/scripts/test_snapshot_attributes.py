from config.settings import SSAS_CUBE
from config.olap_catalog import DIMENSIONS
from services.ssas_connection import execute_mdx


def main():

    # 1. Cles des quatre dimensions

    attributes = [
        "[$Dim_Client].[Client SK]",
        "[$Dim_Credit].[Credit SK]",
        "[$Dim_FinancialProfile].[Financial Profile SK]",
        "[$Dim_Prediction].[Prediction SK]",
    ]

    # 2. Les 17 attributs de l'explorateur OLAP

    attributes.extend(
        item["hierarchy"].replace("[Dim_", "[$Dim_", 1)
        for item in DIMENSIONS.values()
    )

    # 3. Attributs supplementaires des hierarchies

    attributes.extend([
        "[$Dim_Client].[Age Group]",
        "[$Dim_Client].[Age]",
        "[$Dim_Credit].[Duration Band]",
        "[$Dim_Credit].[Purpose]",
    ])

    # 4. Informations sur le modele

    attributes.extend([
        "[$Dim_Prediction].[Model Version]",
        "[$Dim_Prediction].[Decision Threshold]",
    ])

    # 5. Les 12 mesures physiques

    measures = [
        "[Fact Credit Risk].[Credit Count]",
        "[Fact Credit Risk].[Credit Amount]",
        "[Fact Credit Risk].[Duration Months]",
        "[Fact Credit Risk].[Risk Probability]",
        "[Fact Credit Risk].[Actual Risk]",
        "[Fact Credit Risk].[Predicted Risk]",
        "[Fact Credit Risk].[Correct Prediction]",
        "[Fact Credit Risk].[TP]",
        "[Fact Credit Risk].[FP]",
        "[Fact Credit Risk].[TN]",
        "[Fact Credit Risk].[FN]",
        "[Fact Credit Risk].[Error Cost]",
    ]

    return_columns = ",\n        ".join(
        attributes + measures
    )

    query = f"""
    DRILLTHROUGH MAXROWS 2000
    SELECT
        {{[Measures].[Credit Count]}} ON COLUMNS
    FROM [{SSAS_CUBE}]
    RETURN
        {return_columns}
    """

    print("=" * 70)
    print("EXTRACTION COMPLETE DU CUBE SSAS")
    print("=" * 70)

    df = execute_mdx(query)

    print("\nDimensions du resultat :")
    print(f"Nombre de lignes   : {len(df)}")
    print(f"Nombre de colonnes : {len(df.columns)}")

    print("\nColonnes disponibles :")

    for index, column in enumerate(df.columns, start=1):
        print(f"{index:02d}. {column}")

    print("\nApercu du premier credit :")
    print(df.iloc[0].to_string())

    print("\nTypes des colonnes :")
    print(df.dtypes.to_string())

    print("\nValeurs manquantes :")
    print(df.isna().sum().to_string())

    print("\nNombre total de valeurs manquantes :")
    print(df.isna().sum().sum())

    assert len(df) == 1000, "Nombre de lignes incorrect"

    assert len(df.columns) == 39, (
        "Nombre de colonnes incorrect"
    )

    assert df.columns.is_unique, (
        "Colonnes dupliquees"
    )

    print("\nSUCCES : extraction complete.")


if __name__ == "__main__":
    main()