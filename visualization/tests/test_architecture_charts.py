
from services.architecture_charts import (
    create_project_architecture,
    create_star_schema,
)


def main():

    print("=" * 65)
    print("VALIDATION DES DIAGRAMMES D'ARCHITECTURE")
    print("=" * 65)

    architecture = create_project_architecture()

    for node in [
        "dataset",
        "ml",
        "predictions",
        "oltp",
        "dw",
        "ssas",
        "app",
    ]:
        assert node in architecture.source

    print("\nTEST 1 - Architecture globale : SUCCES")

    assert "Requêtes MDX" in architecture.source
    assert "CreditRisk_Cube" in architecture.source

    print("TEST 2 - Integration SSAS : SUCCES")

    schema = create_star_schema()

    for table in [
        "Fact_Credit_Risk",
        "Dim_Client",
        "Dim_Credit",
        "Dim_FinancialProfile",
        "Dim_Prediction",
    ]:
        assert table in schema.source

    print("TEST 3 - Schema en etoile : SUCCES")

    assert schema.source.count("1 : N") == 4

    print("TEST 4 - Relations dimensionnelles : SUCCES")

    print("\n" + "=" * 65)
    print("Validation : 4/4")
    print("=" * 65)


if __name__ == "__main__":
    main()
