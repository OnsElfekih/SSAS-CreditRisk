# CreditRisk Analytics

Application interactive d'analyse multidimensionnelle du risque de crédit, développée dans le cadre du projet d'intégration des prédictions Machine Learning dans un cube SSAS multidimensionnel.

## Application publique

[Accéder à CreditRisk Analytics](https://creditrisk-analytics-713179526225.europe-west1.run.app)

L'application est hébergée sur Google Cloud Run et accessible sans authentification, indépendamment du serveur SSAS et du poste de développement.

## Objectifs

- Exploiter les prédictions du modèle ML dans un environnement OLAP.
- Analyser le risque de crédit selon plusieurs dimensions.
- Évaluer les performances et les erreurs du modèle par segment.
- Visualiser les résultats expérimentaux de SQL OLTP, SQL DW et SSAS.

## Fonctionnalités

| Page | Description |
|---|---|
| Vue d'ensemble | Indicateurs globaux et répartition du risque de crédit. |
| Analyse des risques | Analyse par âge, durée et objet du crédit. |
| Explorateur OLAP | Slice, Dice, Drill-down, Roll-up et Pivot. |
| Évaluation du modèle | Indicateurs de classification, matrice de confusion, erreurs et coûts par segment. |
| Comparaison des performances | Comparaison des moteurs, passage à l'échelle et influence du cache. |
| Architecture et à propos | Architecture du projet, modèle dimensionnel et contributions. |

## Versions de l'application

| Caractéristique | Version native | Version publique |
|---|---|---|
| Branche Git | main | cloud-deployment |
| Source | Cube SSAS | Snapshot exporté de SSAS |
| Moteur analytique | SSAS / MDX | Python / Pandas |
| Connexion ADOMD.NET | Oui | Non |
| Environnement | Windows | Linux |
| Hébergement | Local | Google Cloud Run |
| Dépendance au serveur SSAS | Oui | Non |

La version native est conservée dans la branche main.

La version publique reproduit les opérations analytiques prises en charge à partir des données et métadonnées exportées du cube SSAS. Elle n'exécute pas de requêtes MDX en temps réel.

## Architecture

### Architecture scientifique

German Credit Dataset → Prédictions ML → SQL Server OLTP → Data Warehouse → SSAS Multidimensionnel.

### Architecture de déploiement

SSAS → Export MDX DRILLTHROUGH et métadonnées → Snapshot CSV/JSON → Moteur analytique Python → Streamlit → Docker → Artifact Registry → Cloud Run.

La page de comparaison des performances exploite les fichiers CSV issus des expérimentations originales réalisées avec SQL Server et SSAS.

## Snapshot SSAS

Le Snapshot contient les données détaillées et les métadonnées nécessaires aux analyses.

| Fichier | Contenu |
|---|---|
| cube_data.csv | 1 000 observations et 39 colonnes |
| metadata.json | Informations sur la source et l'extraction |
| members.json | Membres des 17 attributs OLAP |
| hierarchies.json | Niveaux et relations des trois hiérarchies |

Le moteur Snapshot prend en charge :

- 12 mesures physiques.
- 10 mesures calculées.
- 17 attributs OLAP.
- 3 hiérarchies.
- 83 relations parent-enfant.
- Les opérations Slice, Dice, Drill-down, Roll-up et Pivot.

Les ratios sont recalculés à partir des mesures agrégées, afin de conserver la logique des mesures calculées du cube.

## Technologies

- Python 3.11
- Streamlit
- Pandas
- Plotly
- Graphviz
- Docker
- Google Artifact Registry
- Google Cloud Run
- SSAS, MDX et ADOMD.NET pour l'extraction et la validation native

## Structure du dossier

| Élément | Rôle |
|---|---|
| app.py | Point d'entrée et navigation |
| config/ | Configuration, catalogue OLAP et traductions |
| pages/ | Six pages de l'application |
| queries/ | Définitions des requêtes MDX |
| services/ | Agrégation, analyse et visualisation |
| scripts/ | Extraction et vérification des données SSAS |
| snapshot/ | Données et métadonnées exportées |
| tests/ | Modules de validation technique |
| .streamlit/ | Configuration de l'interface |
| requirements.txt | Dépendances de la version publique |
| requirements-local.txt | Dépendances de l'environnement Windows natif |

## Exécution locale de la version Snapshot

Depuis la racine du dépôt :

```powershell
git switch cloud-deployment
cd visualization
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Adresse locale : http://localhost:8501

Aucune connexion SSAS ni installation ADOMD.NET n'est nécessaire pour cette version.

Les fichiers expérimentaux doivent être disponibles dans ../experiments/final_results/.

## Exécution locale de la version native

La version native est disponible dans la branche main.

Prérequis :

- Windows et Python 3.11.
- Instance SSAS multidimensionnelle accessible.
- Cube CreditRisk_Cube déployé et traité.
- Bibliothèque cliente ADOMD.NET.
- Autorisations Windows permettant la consultation du cube.

La configuration est centralisée dans config/settings.py.

| Paramètre | Valeur originale |
|---|---|
| SSAS_SERVER | ASUS_ONS\SSASDEV |
| SSAS_DATABASE | CreditRisk_SSAS |
| SSAS_CUBE | CreditRisk_Cube |
| Authentification | Windows intégrée |

Les paramètres peuvent être adaptés dans un fichier .env local non versionné, notamment ADOMD_PATH.

Depuis le dossier visualization de la branche main :

```powershell
python -m pip install -r requirements-local.txt
python -m streamlit run app.py
```

## Construction Docker

Depuis la racine du dépôt, sur la branche cloud-deployment :

```powershell
docker build -t creditrisk-analytics:1.0 .
docker run --rm -p 127.0.0.1:8502:8080 creditrisk-analytics:1.0
```

Adresse de test : http://localhost:8502

L'image Linux contient l'application, le Snapshot et les résultats expérimentaux. Les services natifs SSAS, les fichiers .env et les environnements virtuels sont exclus du contexte Docker.

## Déploiement Google Cloud

Configuration utilisée :

| Paramètre | Valeur |
|---|---|
| Projet | ssas-creditrisk-analytics |
| Région | europe-west1 |
| Dépôt Artifact Registry | creditrisk-repo |
| Service Cloud Run | creditrisk-analytics |
| Image | creditrisk-analytics:1.0 |
| CPU | 1 vCPU |
| Mémoire | 512 Mio |
| Instances minimales | 0 |
| Instances maximales | 1 |
| Port | 8080 |
| Timeout | 300 secondes |
| Accès | Public, sans authentification |

Après configuration du projet, de la facturation, des API et du dépôt Artifact Registry :

```powershell
gcloud auth configure-docker europe-west1-docker.pkg.dev

docker tag creditrisk-analytics:1.0 europe-west1-docker.pkg.dev/ssas-creditrisk-analytics/creditrisk-repo/creditrisk-analytics:1.0

docker push europe-west1-docker.pkg.dev/ssas-creditrisk-analytics/creditrisk-repo/creditrisk-analytics:1.0

gcloud run deploy creditrisk-analytics `
    --image=europe-west1-docker.pkg.dev/ssas-creditrisk-analytics/creditrisk-repo/creditrisk-analytics:1.0 `
    --project=ssas-creditrisk-analytics `
    --region=europe-west1 `
    --platform=managed `
    --port=8080 `
    --cpu=1 `
    --memory=512Mi `
    --min-instances=0 `
    --max-instances=1 `
    --timeout=300 `
    --allow-unauthenticated
```

Le déploiement initial a été réalisé le 2 janvier 2027.

## Validation technique

La version native a été validée avec 17 modules de test le 1er janvier 2027.

La version Snapshot a été validée le 2 janvier 2027.

| Module | Résultat |
|---|---:|
| Moteur Snapshot | 7/7 |
| Opérations OLAP | 7/7 |
| Hiérarchies | 9/9 |
| Pivot | 7/7 |
| Services Dashboard | 9/9 |
| Parité SSAS / Snapshot | 12/12 |
| Total | 51/51 |

### Tests indépendants de SSAS

```powershell
python -m tests.test_snapshot_service
python -m tests.test_snapshot_olap
python -m tests.test_snapshot_hierarchies
python -m tests.test_snapshot_pivot
python -m tests.test_snapshot_dashboard
```

### Comparaison directe avec SSAS

Ce test nécessite Windows, ADOMD.NET, les dépendances natives et un serveur SSAS accessible.

```powershell
python -m tests.test_snapshot_ssas_parity
```

Le service olap_live_service.py interroge directement SSAS. Les services Snapshot calculent indépendamment les résultats à partir des fichiers exportés.

La comparaison confirme notamment :

- 17/17 attributs et analyses concordants.
- 10/10 niveaux hiérarchiques concordants.
- 83/83 relations concordantes en Drill-down.
- 83/83 relations concordantes en Roll-up.
- Concordance des opérations Slice, Dice et Pivot.
- Concordance des mesures de classification et des mesures indéfinies testées.

### Validation fonctionnelle Cloud Run

Les neuf vérifications fonctionnelles ont été réalisées avec succès :

- Accès sans authentification Google.
- Vue d'ensemble.
- Analyse des risques.
- Explorateur OLAP et opérations interactives.
- Évaluation du modèle.
- Comparaison des performances.
- Architecture et à propos.
- Rechargement des données.
- Accès avec le PC local éteint.

## Actualisation du Snapshot

L'actualisation nécessite un environnement Windows connecté au cube SSAS.

Depuis le dossier visualization, avec les dépendances natives installées :

```powershell
python -m scripts.export_ssas_snapshot
python -m scripts.export_olap_metadata
python -m tests.test_snapshot_ssas_parity
```

Relancer ensuite les tests Snapshot avant de construire une nouvelle image Docker, de la publier avec un nouveau tag et de redéployer le service Cloud Run.

Le bouton Recharger les données de l'application publique vide les caches et relit les fichiers embarqués. Il ne déclenche pas une nouvelle extraction depuis SSAS.

## Principaux résultats

### Analyse du risque de crédit

| Indicateur | Valeur |
|---|---:|
| Nombre de crédits | 1 000 |
| Montant total | 3 271 258 DM |
| Taux de risque réel | 30 % |
| Taux de risque prédit | 63,5 % |
| Dimensions du cube | 4 |
| Mesures du cube | 22 |
| Attributs exposés dans l'explorateur | 17 |
| Mesures exposées dans l'explorateur | 19 |

### Évaluation du modèle sur le jeu de test

| Indicateur | Valeur |
|---|---:|
| Version du modèle | 12 |
| Nombre de crédits évalués | 200 |
| Exactitude | 60 % |
| Précision | 42,06 % |
| Rappel | 88,33 % |
| F1-Score | 56,99 % |
| Coût total des erreurs | 108 |

### Comparaison des performances

Les expérimentations comprennent 480 mesures individuelles sur quatre volumes de données et deux états du cache.

Résultats de l'expérience E02 à un million de crédits, à cache chaud :

| Moteur | Temps moyen |
|---|---:|
| SQL OLTP | 427,90 ms |
| SQL DW | 436,02 ms |
| SSAS | 5,86 ms |

SSAS présente un facteur d'accélération de 73,08 par rapport à SQL OLTP et de 74,47 par rapport à SQL DW dans cette configuration expérimentale.

Ces résultats proviennent des moteurs natifs et non du moteur Snapshot ou de Cloud Run.

## Périmètre et limites

- L'application exploite les prédictions existantes sans réentraîner le modèle ML.
- Les volumes expérimentaux supérieurs à 1 000 crédits sont obtenus par réplication des données initiales.
- Les résultats de performance dépendent de la requête, du matériel et des mécanismes de cache.
- Les résultats du benchmark sont historiques.
- Le Snapshot représente un état exporté du cube, sans synchronisation automatique.
- La parité est validée pour les scénarios testés et ne couvre pas toutes les fonctionnalités de SSAS.
- Le démarrage de Cloud Run après une période d'inactivité peut augmenter le temps du premier accès.
- L'hébergement et le stockage peuvent entraîner des frais.
- Un budget mensuel d'alerte ne constitue pas un plafond de dépenses.
- La disponibilité du lien dépend du maintien du service et de sa facturation.

## Auteurs

- ELFEKIH Ons
- Eya GUIZANI

Projet académique — SSAS multidimensionnel

Année universitaire 2026–2027

## Ressources

- [Application publique](https://creditrisk-analytics-713179526225.europe-west1.run.app)
- [Dépôt GitHub du projet](https://github.com/OnsElfekih/SSAS-CreditRisk)
- [Article scientifique](../docs/article/article_SSAS.pdf)
