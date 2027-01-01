
import graphviz


def create_base_graph():

    graph = graphviz.Digraph()

    graph.attr(
        bgcolor="transparent",
        rankdir="TB",
        pad="0.3",
        nodesep="0.5",
        ranksep="0.6",
    )

    graph.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fillcolor="#1E293B",
        color="#475569",
        fontcolor="#F1F5F9",
        fontname="Arial",
        fontsize="12",
        margin="0.25,0.15",
    )

    graph.attr(
        "edge",
        color="#94A3B8",
        fontcolor="#CBD5E1",
        fontname="Arial",
        fontsize="10",
        arrowsize="0.8",
    )

    return graph


def create_project_architecture():

    graph = create_base_graph()

    graph.node(
        "dataset",
        "German Credit Dataset\n1 000 observations",
    )

    graph.node(
        "ml",
        "Pipeline MLOps\nModèle version 12",
    )

    graph.node(
        "predictions",
        "Prédictions ML\nProbabilités et classes prédites",
    )

    graph.node(
        "oltp",
        "SQL Server — OLTP\nBase relationnelle normalisée",
    )

    graph.node(
        "dw",
        "Data Warehouse\nSchéma en étoile",
    )

    graph.node(
        "ssas",
        "SSAS multidimensionnel\nCreditRisk_Cube",
        fillcolor="#1E3A8A",
        color="#3B82F6",
        penwidth="2",
    )

    graph.node(
        "app",
        "CreditRisk Analytics\nStreamlit et Plotly",
        fillcolor="#064E3B",
        color="#10B981",
    )

    graph.edge("dataset", "ml")
    graph.edge("ml", "predictions")
    graph.edge("dataset", "oltp")
    graph.edge("predictions", "oltp", label="Import CSV")
    graph.edge("oltp", "dw", label="Transformation SQL")
    graph.edge("dw", "ssas", label="Traitement du cube")
    graph.edge("ssas", "app", label="Requêtes MDX")

    return graph


def create_star_schema():

    graph = create_base_graph()

    graph.node(
        "fact",
        "Fact_Credit_Risk\n\n"
        "Nombre de crédits\n"
        "Montant et durée\n"
        "Probabilité de risque\n"
        "Risques réel et prédit\n"
        "TP, TN, FP, FN\n"
        "Prédictions correctes\n"
        "Coût des erreurs",
        fillcolor="#1E3A8A",
        color="#3B82F6",
        penwidth="2",
    )

    graph.node(
        "client",
        "Dim_Client\n\n"
        "Âge\n"
        "Emploi\n"
        "Profession\n"
        "Logement",
    )

    graph.node(
        "credit",
        "Dim_Credit\n\n"
        "Objet du crédit\n"
        "Groupe de montant\n"
        "Durée",
    )

    graph.node(
        "financial",
        "Dim_FinancialProfile\n\n"
        "Compte courant\n"
        "Épargne\n"
        "Historique de crédit",
    )

    graph.node(
        "prediction",
        "Dim_Prediction\n\n"
        "Version du modèle\n"
        "Train / Test\n"
        "Classes réelle et prédite\n"
        "Résultat de classification",
    )

    with graph.subgraph() as top:
        top.attr(rank="same")
        top.node("client")
        top.node("credit")

    with graph.subgraph() as bottom:
        bottom.attr(rank="same")
        bottom.node("financial")
        bottom.node("prediction")

    graph.edge("client", "fact", label="1 : N")
    graph.edge("credit", "fact", label="1 : N")

    graph.edge(
        "fact", "financial",
        label="1 : N",
        dir="back",
    )

    graph.edge(
        "fact", "prediction",
        label="1 : N",
        dir="back",
    )

    return graph
