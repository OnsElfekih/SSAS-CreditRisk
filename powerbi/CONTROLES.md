# Contrôles et validation du rapport Power BI

## Fichiers

- 121 fichiers JSON PBIR validés contre les schémas publics Microsoft, aucune erreur.
- 7 tables et 88 mesures, 5 relations : désérialisation réussie avec Microsoft.AnalysisServices.Tabular.TmdlSerializer.
- Syntaxe des 3 partitions M analysée avec @microsoft/powerquery-parser : aucune erreur.
- Toutes les références de champs des 52 visuels de données existent dans le modèle ; aucun chevauchement géométrique des 111 visuels (hors limites internes de rendu Desktop).
- Les 2 CSV sources sont encodés sans modification du contenu dans les partitions M.

## Provenance

- Benchmark, blob Git 4d67fd767f4ad24128427abc38fdcbe463e6bf89.
- Prédictions, blob Git 4b3ab2a4913cd3eca71c6b8de8cffda8e8989abb.

## Moyennes calculées sur les CSV bruts (ms)

|Volume|Cache|SQL OLTP|SQL DW|SSAS|
|---:|---|---:|---:|---:|
|1000|Warm|7.9287|6.6036|6.0926|
|1000|Cold|9.2239|9.9127|8.3655|
|10000|Warm|35.0148|28.8882|6.0421|
|10000|Cold|43.6528|31.9179|10.3208|
|100000|Warm|48.8223|51.2740|5.3137|
|100000|Cold|96.1345|110.4574|23.4062|
|1000000|Warm|427.9008|436.0235|5.8553|
|1000000|Cold|474.4112|507.2256|34.8377|

- Accélération OLTP/SSAS à 1M chaud : 73.08× ; DW/SSAS : 74.47×.
- Réductions : 98.63% et 98.66%.

## Contrôles ML

- 1000 crédits ; 3271258 DM ; réel 30.0% ; prédit 63.5%.
- Test : n=200, TP=53, TN=67, FP=73, FN=7.
- Accuracy=60.00% ; précision=42.06% ; rappel=88.33% ; F1=56.99%.
- Coût total=108 ; coût moyen=0.54.

## Validation dans Power BI Desktop

Date : 02/01/2027.

| Controle | Resultat |
|---|---|
| Ouverture du PBIX | PASS |
| Affichage des donnees du PBIX sans actualisation | PASS |
| Ouverture du PBIP | PASS |
| Chargement des donnees du PBIP apres actualisation | PASS |
| Presence des 7 pages dans la definition PBIR | PASS |
| Presence des 111 elements visuels | PASS |
| Presence des 7 tables TMDL | PASS |
| Exclusion du cache local du versionnement | PASS |

Le PBIP necessite une actualisation initiale en l'absence
du cache local Power BI. Ce comportement est attendu.

Les tests ont ete realises apres integration du rapport
dans le dossier powerbi/ du depot local.

La validation exhaustive de chaque mesure DAX et de chaque
interaction visuelle reste distincte de ces tests d'ouverture.

