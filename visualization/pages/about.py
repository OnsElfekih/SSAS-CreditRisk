
import streamlit as st

from services.architecture_charts import (
    create_project_architecture,
    create_star_schema,
)


# ==================================================
# 1. Présentation du projet
# ==================================================

st.title("Architecture et à propos")

st.caption(
    "Présentation de la solution, de son architecture "
    "et de ses contributions analytiques."
)

st.divider()

st.subheader("Présentation du projet")

with st.container(border=True):

    st.markdown(
        """
        **Intégration des prédictions du risque de crédit
        dans un cube OLAP : étude comparative de SQL Server
        et SSAS**

        Ce projet propose une solution d'analyse
        multidimensionnelle du risque de crédit à partir
        des prédictions d'un modèle de Machine Learning.

        Les données et les résultats de prédiction sont
        intégrés dans un entrepôt de données, puis exploités
        à travers un cube SSAS multidimensionnel.
        """
    )

    st.markdown("**Objectifs du projet**")

    st.markdown(
        """
        - Intégrer les prédictions ML dans un environnement OLAP.
        - Analyser le risque de crédit selon plusieurs dimensions.
        - Évaluer les performances du modèle par segment.
        - Comparer les performances de SQL OLTP, SQL DW et SSAS.
        - Étudier le passage à l'échelle des trois architectures.
        """
    )

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Crédits du jeu initial",
    "1 000",
    border=True,
)

col2.metric(
    "Dimensions du cube",
    "4",
    border=True,
)

col3.metric(
    "Mesures disponibles",
    "22",
    border=True,
)

col4.metric(
    "Volume maximal testé",
    "1 000 000",
    border=True,
)


# ==================================================
# 2. Architecture globale
# ==================================================

st.divider()

st.subheader("Architecture globale")

st.caption(
    "Flux d'intégration des données et des prédictions, "
    "depuis le jeu de données jusqu'à l'application."
)

with st.container(border=True):

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.graphviz_chart(
            create_project_architecture(),
            width=450,
        )

st.markdown(
    """
    Le modèle ML fournit les probabilités et les classes
    de risque prédites. Ces résultats sont intégrés dans
    SQL Server, puis transférés vers l'entrepôt de données.

    SSAS assure l'exploitation multidimensionnelle des
    données. La version locale interroge le cube en MDX.
    La version publique exploite un export du cube SSAS
    et reproduit les analyses avec Python, sans connexion
    au serveur local.
    """
)


# ==================================================
# 3. Modélisation dimensionnelle
# ==================================================

st.divider()

st.subheader("Modélisation dimensionnelle")

st.caption(
    "Organisation des données selon un schéma en étoile."
)

with st.container(border=True):

    left, center, right = st.columns([1, 3, 1])

    with center:

        st.graphviz_chart(
            create_star_schema(),
            width=650,
        )

    st.caption(
        "Représentation simplifiée des dimensions "
        "et de la table de faits."
    )

with st.container(border=True):

    st.markdown("**Grain de la table de faits**")

    st.write(
        "Une observation correspond à une demande "
        "de crédit associée à une version du modèle."
    )

    st.markdown("**Dimensions du cube**")

    st.markdown(
        """
        - **Client :** caractéristiques démographiques
          et professionnelles.
        - **Crédit :** montant, durée et objet du crédit.
        - **Profil financier :** compte courant, épargne
          et historique de crédit.
        - **Prédiction :** version du modèle, partition
          des données et résultats de classification.
        """
    )

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.markdown("**Mesures physiques**")

        st.metric("Nombre de mesures", "12")

        st.markdown(
            """
            - Nombre et montant des crédits.
            - Durée et probabilité de risque.
            - Risques réel et prédit.
            - Prédictions correctes.
            - TP, TN, FP et FN.
            - Coût des erreurs.
            """
        )

with col2:

    with st.container(border=True):

        st.markdown("**Mesures calculées en MDX**")

        st.metric("Nombre de mesures", "10")

        st.markdown(
            """
            - Montant et durée moyens.
            - Taux de risque réel et prédit.
            - Probabilité moyenne.
            - Exactitude et précision.
            - Rappel et F1-Score.
            - Coût moyen des erreurs.
            """
        )

st.markdown("**Hiérarchies multidimensionnelles**")

col1, col2, col3 = st.columns(3)

with col1:

    with st.container(border=True):

        st.markdown("**Âge du client**")

        st.markdown(
            """
            Groupe d'âge

            ↓

            Tranche d'âge

            ↓

            Âge
            """
        )

with col2:

    with st.container(border=True):

        st.markdown("**Durée du crédit**")

        st.markdown(
            """
            Groupe de durée

            ↓

            Tranche de durée
            """
        )

with col3:

    with st.container(border=True):

        st.markdown("**Objet du crédit**")

        st.markdown(
            """
            Catégorie du crédit

            ↓

            Objet du crédit
            """
        )


# ==================================================
# 4. Architecture technique
# ==================================================

st.divider()

st.subheader("Architecture technique")

technologies = [
    (
        "Machine Learning et MLOps",
        "Production et gestion des prédictions "
        "du modèle de risque de crédit.",
    ),
    (
        "SQL Server — OLTP",
        "Stockage relationnel normalisé des données "
        "et des prédictions.",
    ),
    (
        "SQL Server — Data Warehouse",
        "Intégration et organisation dimensionnelle "
        "des données.",
    ),
    (
        "SSAS multidimensionnel",
        "Construction du cube OLAP, agrégation "
        "et analyse multidimensionnelle.",
    ),
    (
        "MDX",
        "Interrogation du cube et définition "
        "des mesures calculées.",
    ),
    (
        "Python et ADOMD.NET",
        "Connexion locale au cube et extraction "
        "des résultats analytiques.",
    ),
    (
        "Streamlit",
        "Construction de l'interface interactive.",
    ),
    (
        "Plotly",
        "Visualisation dynamique des résultats.",
    ),
]

for index in range(0, len(technologies), 2):

    columns = st.columns(2)

    for column, technology in zip(
        columns,
        technologies[index:index + 2],
    ):

        with column:

            with st.container(border=True):

                st.markdown(f"**{technology[0]}**")

                st.write(technology[1])


# ==================================================
# 5. Contributions du projet
# ==================================================

st.divider()

st.subheader("Contributions du projet")

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.markdown(
            "**Intégration ML et OLAP**"
        )

        st.write(
            "Exploitation des prédictions du modèle "
            "dans un cube multidimensionnel, "
            "sans réentraînement du modèle."
        )

with col2:

    with st.container(border=True):

        st.markdown(
            "**Exploration multidimensionnelle**"
        )

        st.write(
            "Analyse interactive par Slice, Dice, "
            "Drill-down, Roll-up et Pivot."
        )

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.markdown(
            "**Évaluation analytique du modèle**"
        )

        st.write(
            "Analyse des performances, des erreurs "
            "de classification et de leurs coûts "
            "selon différents segments."
        )

with col2:

    with st.container(border=True):

        st.markdown(
            "**Comparaison expérimentale**"
        )

        st.write(
            "Évaluation des temps d'exécution de "
            "SQL OLTP, SQL DW et SSAS sur quatre "
            "volumes et deux états du cache."
        )

st.markdown("**Principaux résultats expérimentaux**")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Mesures expérimentales",
    "480",
    border=True,
)

col2.metric(
    "Accélération SSAS / OLTP",
    "73,08×",
    border=True,
)

col3.metric(
    "Accélération SSAS / DW",
    "74,47×",
    border=True,
)

st.caption(
    "Facteurs d'accélération observés pour l'expérience "
    "E02 — Dice, à un million de crédits et à cache chaud."
)

st.info(
    "L'apport principal du projet concerne l'exploitation "
    "analytique des prédictions et les performances "
    "des requêtes OLAP. Il ne consiste pas à améliorer "
    "les performances prédictives du modèle ML."
)

with st.expander("Périmètre et limites du projet"):

    st.markdown(
        """
        - Le jeu de données initial contient 1 000 observations.
        - Les grands volumes sont obtenus par réplication
          synthétique des données initiales.
        - Les performances du modèle sont évaluées
          uniquement sur les 200 observations de test.
        - Les gains de temps concernent l'expérience E02
          et l'environnement expérimental utilisé.
        - Le coût de traitement du cube n'est pas inclus
          dans les temps de réponse mesurés.
        - Les mécanismes de cache des moteurs sont différents.
        """
    )


# ==================================================
# 6. Auteurs et ressources
# ==================================================

st.divider()

st.subheader("Auteurs et ressources")

with st.container(border=True):

    st.markdown("**Projet académique — SSAS multidimensionnel**")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Ons ELFEKIH**")

    with col2:

        st.markdown("**Eya GUIZANI**")

    st.caption("Année universitaire 2026–2027")

    st.divider()

    st.markdown("**Article scientifique**")

    st.write(
        "Intégration des prédictions du risque de crédit "
        "dans un cube OLAP : étude comparative de "
        "SQL Server et SSAS."
    )

    col1, col2 = st.columns(2)

    col1.link_button(
        "Consulter l'article",
        "https://github.com/OnsElfekih/SSAS-CreditRisk/"
        "blob/main/docs/article/article_SSAS.pdf",
        icon=":material/description:",
        width="stretch",
    )

    col2.link_button(
        "Consulter le dépôt GitHub",
        "https://github.com/OnsElfekih/SSAS-CreditRisk",
        icon=":material/code:",
        width="stretch",
    )

st.divider()

st.caption(
    "CreditRisk Analytics — Projet d'analyse "
    "multidimensionnelle du risque de crédit."
)
