\# CreditRisk Analytics



Application interactive d'analyse multidimensionnelle du risque de crédit, développée dans le cadre du projet d'intégration des prédictions Machine Learning dans un cube SSAS multidimensionnel.



\## Objectifs



\- Exploiter les prédictions du modèle ML dans un environnement OLAP.

\- Analyser le risque de crédit selon plusieurs dimensions.

\- Évaluer les performances et les erreurs du modèle par segment.

\- Visualiser les résultats expérimentaux de SQL OLTP, SQL DW et SSAS.



\## Fonctionnalités



| Page | Description |

|---|---|

| Vue d'ensemble | Indicateurs globaux et répartition du risque de crédit. |

| Analyse des risques | Analyse par âge, durée et objet du crédit. |

| Explorateur OLAP | Analyse interactive avec Slice, Dice, Drill-down, Roll-up et Pivot. |

| Évaluation du modèle | Indicateurs de classification, matrice de confusion, erreurs et coûts par segment. |

| Comparaison des performances | Comparaison des moteurs, passage à l'échelle et influence du cache. |

| Architecture et à propos | Architecture du projet, modèle dimensionnel et contributions. |



\## Architecture technique



L'application interroge directement le cube SSAS multidimensionnel à travers des requêtes MDX exécutées avec ADOMD.NET.



Flux principal :



German Credit Dataset → Prédictions ML → SQL Server OLTP → Data Warehouse → SSAS → CreditRisk Analytics.



La page de comparaison des performances exploite les fichiers CSV issus des expérimentations réalisées précédemment.



\## Technologies



\- Python 3.11

\- Streamlit

\- Plotly

\- Pandas

\- Python.NET

\- ADOMD.NET

\- Graphviz

\- SQL Server Analysis Services

\- MDX



\## Structure du dossier



| Élément | Rôle |

|---|---|

| app.py | Point d'entrée et navigation |

| config/ | Configuration, catalogue OLAP et traductions |

| pages/ | Six pages de l'application |

| queries/ | Requêtes MDX |

| services/ | Connexion SSAS, traitement et visualisation |

| tests/ | Modules de validation technique |

| .streamlit/ | Configuration de l'interface |

| requirements-local.txt | Dépendances Python |



\## Prérequis



\- Windows.

\- Python 3.11.

\- Instance SSAS multidimensionnelle accessible.

\- Cube CreditRisk\_Cube déployé et traité.

\- Bibliothèque cliente ADOMD.NET installée.

\- Autorisations Windows permettant la consultation du cube.

\- Résultats expérimentaux disponibles dans ../experiments/final\_results/.



\## Installation locale



Depuis le dossier visualization :



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

python -m pip install -r requirements-local.txt

```



\## Configuration SSAS



La configuration est centralisée dans config/settings.py.



| Paramètre | Valeur utilisée dans le projet |

|---|---|

| SSAS\_SERVER | ASUS\_ONS\\SSASDEV |

| SSAS\_DATABASE | CreditRisk\_SSAS |

| SSAS\_CUBE | CreditRisk\_Cube |

| Authentification | Windows intégrée |



Les paramètres doivent être adaptés à l'environnement d'exécution. Ils peuvent être définis dans un fichier .env local, non versionné.



Le chemin de la bibliothèque ADOMD.NET peut également être configuré avec la variable ADOMD\_PATH.



\## Lancement



```powershell

python -m streamlit run app.py

```



L'application est accessible par défaut à l'adresse :



http://localhost:8501



\## Validation technique



La version locale a été validée le 1er janvier 2027.



\- Compilation des fichiers Python réussie.

\- Compatibilité des dépendances vérifiée.

\- 17 modules de test exécutés avec succès.

\- Aucun échec détecté dans les journaux de validation.

\- Vérification visuelle des six pages.



Exemples de tests :



```powershell

python -m tests.test\_ssas\_connection

python -m tests.test\_olap\_operations

python -m tests.test\_hierarchy\_operations

python -m tests.test\_model\_evaluation

python -m tests.test\_benchmark\_service

```



\## Principaux résultats



\### Analyse du risque de crédit



| Indicateur | Valeur |

|---|---:|

| Nombre de crédits | 1 000 |

| Taux de risque réel | 30 % |

| Taux de risque prédit | 63,5 % |

| Dimensions du cube | 4 |

| Mesures du cube | 22 |

| Attributs exposés dans l'explorateur | 17 |

| Mesures exposées dans l'explorateur | 19 |



\### Évaluation du modèle sur le jeu de test



| Indicateur | Valeur |

|---|---:|

| Version du modèle | 12 |

| Nombre de crédits évalués | 200 |

| Exactitude | 60 % |

| Précision | 42,06 % |

| Rappel | 88,33 % |

| F1-Score | 56,99 % |

| Coût total des erreurs | 108 |



\### Comparaison des performances



Les expérimentations comprennent 480 mesures individuelles sur quatre volumes de données et deux états du cache.



Résultats de l'expérience E02 à un million de crédits, à cache chaud :



| Moteur | Temps moyen |

|---|---:|

| SQL OLTP | 427,90 ms |

| SQL DW | 436,02 ms |

| SSAS | 5,86 ms |



SSAS présente un facteur d'accélération de 73,08 par rapport à SQL OLTP et de 74,47 par rapport à SQL DW dans cette configuration expérimentale.



\## Périmètre et limites



\- L'application exploite les prédictions existantes sans réentraîner le modèle ML.

\- Les volumes expérimentaux supérieurs à 1 000 crédits sont obtenus par réplication des données initiales.

\- Les résultats de performance dépendent de la requête étudiée, de la configuration matérielle et des mécanismes de cache.

\- Les résultats du benchmark sont historiques et ne correspondent pas à des mesures exécutées en direct depuis l'interface.

\- La version locale repose sur une connexion Windows directe à SSAS. Un déploiement cloud nécessite une adaptation de l'accès aux données.



\## Auteurs



\- ELFEKIH Ons

\- Eya GUIZANI



Projet académique — SSAS multidimensionnel

Année universitaire 2026–2027



\## Ressources



\- \[Dépôt GitHub du projet](https://github.com/OnsElfekih/SSAS-CreditRisk)

\- \[Article scientifique](../docs/article/article\_SSAS.pdf)
