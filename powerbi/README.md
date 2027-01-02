# SSAS CreditRisk — rapport Power BI Desktop éditable

**Auteurs du projet : Ons ELFEKIH et Eya GUIZANI** · IT Business School · 2026–2027.

## Ouverture du rapport

Deux formats sont disponibles :

### PBIX - Consultation et soutenance

1. Ouvrir `SSAS_CreditRisk_Dashboard.pbix` dans Power BI Desktop.
2. Les donnees sont deja chargees dans le modele.
3. Parcourir les sept pages et utiliser les filtres interactifs.

### PBIP - Developpement et versionnement Git

1. Cloner le depot GitHub.
2. Ouvrir `powerbi/SSAS_CreditRisk_Dashboard.pbip`.
3. Conserver les dossiers `.Report` et `.SemanticModel` a cote du fichier PBIP.
4. Lors de la premiere ouverture, cliquer sur Accueil > Actualiser.
5. Enregistrer les modifications avec Ctrl+S.

Le cache local `cache.abf` est volontairement exclu de Git.
Les donnees sources sont embarquees dans les partitions Import.
Aucune connexion a SQL Server ou SSAS n'est necessaire pour consulter ce rapport.

## Pages (format 1600 × 900, 16:9)

- 00 Page de garde
- 01 Synthèse du projet
- 02 Trois moteurs, logique SQL / MDX et résultat E02 reconstitué depuis les données
- 03 Temps d'exécution, accélérations, moyenne, médiane et dispersion
- 04 Analyse des écarts, cache, lectures logiques et plans SQL
- 05 Analyse OLAP : slice, dice, drill-down, roll-up et pivot
- 06 Prédictions ML : résultats globaux, jeu de test, confusion, erreurs et coûts par segment

## Interactions à montrer en soutenance

- **Page 03** : choisir 1M / Chaud, puis Froid et les autres volumes. Les quatre KPI d'accélération et de gain sont toujours fixés au scénario 1M chaud ; les trois autres analyses se recalculent selon les filtres. Sans sélection de volume/cache, les comparatifs utilisent 1M / Chaud et la courbe utilise tous les volumes / Chaud. Le sélecteur de volume filtre aussi la courbe.
- **Page 05** : sélectionner Test dans le segment Jeu pour un slice. Sélectionner deux tranches d'âge et deux groupes de durée pour un dice. Développer les lignes des matrices âge et objet, puis les réduire. Les deux matrices âge × durée et durée × âge montrent le pivot des mêmes indicateurs. Les filtres d'objet, compte, historique et risque s'appliquent à ces matrices.
- **Page 06** : les quatre KPI globaux se rapportent toujours aux 1 000 crédits, les six KPI d'évaluation toujours aux 200 crédits du test. Cliquer sur une tranche d'âge ou un compte pour examiner les erreurs du segment ; les KPI de référence restent fixes.

## Rigueur scientifique

- Les valeurs de benchmark proviennent des 480 exécutions E02 historiques. Les volumes supérieurs à 1K sont obtenus par réplication des 1 000 observations réelles ; les résultats ne sont pas généralisables à toutes les charges analytiques.
- Les requêtes et les plans SQL/MDX sont dans le dépôt ; les extraits de la page 02 sont simplifiés. Sa table reproduit les quatre segments E02 de référence à 1K d'après le CSV des prédictions, et ne constitue pas une nouvelle exécution de ces moteurs.
- SQL et SSAS ont des mécanismes de cache différents. Les temps dépendent de la configuration matérielle et logicielle ; le traitement du cube est exclu. Les traces SSAS binaires ne sont pas chiffrées sans un décodage vérifié.
- Le rapport est un modèle Import Power BI de restitution. Il n'est pas une connexion live au cube SSAS multidimensionnel ; les opérations affichées sont des interactions Power BI illustrant les opérations OLAP documentées dans le projet. Le Snapshot Streamlit ne remplace pas un moteur SSAS natif.
- Le cube améliore l'exploitation analytique des prédictions et non leurs performances prédictives. Coût : FP = 1, FN = 5 (unités de coût, pas des DM).

## Données et contrôles

`Sources/` contient les statistiques E02 validées et les lectures logiques. Les CSV bruts du benchmark et des prédictions sont conservés dans leurs dossiers d'origine dans le dépôt. Les partitions Import incorporent directement leurs données pour éviter les erreurs de chemin et d'identification de source. Le modèle initial est conservé : 7 tables, 5 relations dimension→faits, 88 mesures DAX, 3 hiérarchies analytiques sur CreditsML. Les 52 visuels liés aux données et 59 zones textuelles sont des composants natifs PBIR, et non des images.

- Benchmark : [E02_Final_All_Volumes_Raw.csv](../experiments/final_results/E02_Final_All_Volumes_Raw.csv), blob Git `4d67fd767f4ad24128427abc38fdcbe463e6bf89` ; 480 observations, 24 groupes de 20.
- CreditsML : [predictions_ssas.csv](../data/predictions_ssas.csv), blob Git `4b3ab2a4913cd3eca71c6b8de8cffda8e8989abb` (identifiant complet consigné dans `CONTROLES.md`) ; 1 000 observations. Les catégories âge/durée/objet reprennent les règles de [02_CreditRisk_DW.sql](../sql/02_CreditRisk_DW.sql).
- LogicalReads : huit observations E02 validées dans le kit projet.

**Validation :** les contrôles structurels et syntaxiques ont été complétés par une ouverture des deux formats dans Power BI Desktop. Le PBIX affiche directement les données. Le PBIP affiche correctement les données après actualisation. Voir [CONTROLES.md](CONTROLES.md).
