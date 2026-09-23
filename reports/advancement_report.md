---
title: "Rapport d'avancement du projet"
author: "ENAGEO - Entreprise Nationale de Géophysique"
geometry:
  - top=0.8in
  - bottom=0.8in
  - left=0.8in
  - right=0.8in
fontsize: 14pt
---

**Projet :** Classification et détection d'anomalies pour la réduction des faux positifs dans un SOC  
**Dataset :** CICIDS2017  
**Référence :** objectifs et livrables définis dans `stage.md`

## Synthèse

Le projet dispose d'une base technique cohérente : le dataset CICIDS2017 est présent, les notebooks couvrent le cycle EDA → prétraitement → modèles supervisés → détection non supervisée → comparaison, et le dépôt contient une baseline à règles ainsi qu'une première intégration Elasticsearch/Kibana.

Cependant, le projet est actuellement au stade de **prototype implémenté mais non démontré**. Les éléments nécessaires pour satisfaire pleinement le stage — résultats expérimentaux reproductibles, comparaison chiffrée ML/règles, tableau de bord Kibana réalisé et rapport final — ne sont pas encore fournis dans le dépôt.

## Comparaison avec les exigences de `stage.md`

| Exigence du stage | État constaté | Évaluation |
|---|---|---|
| Analyser les données CICIDS2017 | Notebook EDA, statistiques descriptives et distribution des labels disponibles | Partiellement réalisé |
| Nettoyer et préparer le dataset | Chargement multi-CSV, suppression de NaN/∞, doublons et flux invalides ; normalisation prévue | Réalisé techniquement |
| Gérer le déséquilibre des classes | Pondération de classes pour les modèles ; regroupement de classes rares | Partiellement réalisé |
| Classifier faux positifs / vrais positifs par apprentissage supervisé | Random Forest et XGBoost implémentés | Implémenté, résultats absents |
| Détecter les anomalies en non supervisé | Isolation Forest implémentée sur trafic bénin | Implémenté, résultats absents |
| Validation croisée et tuning léger | Grid search XGBoost prévu dans le notebook | Partiellement réalisé ; aucune sortie sauvegardée |
| Comparer ML avec une baseline par règles | Règles seuils et notebook de comparaison présents | Implémenté, comparaison non démontrée |
| Mesurer FP, TP, précision, rappel, F1 et ROC | Code de métriques et de courbes présent | Implémenté, aucune métrique finale fournie |
| Exporter les prédictions vers Kibana | Script d'indexation Elasticsearch disponible | Réalisé techniquement, non démontré |
| Construire un dashboard Kibana | Docker Compose Elasticsearch/Kibana présent | Non réalisé : aucun dashboard/export/capture |
| Rédiger le rapport concis et préparer la soutenance | Dossier `reports/` sans rapport final ni support de présentation | Non réalisé |

## Éléments réalisés dans le dépôt

### 1. Organisation du projet

La structure est adaptée au sujet :

- `data/raw/` contient les CSV CICIDS2017 ;
- `notebooks/` contient cinq notebooks suivant les étapes du projet ;
- `src/` contient le prétraitement, les modèles, les règles et l'export Kibana ;
- `dashboard/` contient un environnement Elasticsearch/Kibana via Docker Compose ;
- `tests/` contient des tests unitaires pour le prétraitement et la baseline de règles.

### 2. Étude et prétraitement

Les éléments présents comprennent : chargement multi-CSV, nettoyage des en-têtes, suppression des valeurs manquantes/infinies/dupliquées, retrait des flux invalides, création des labels binaires et multi-classes, suppression des variables constantes, séparation des données et normalisation.

L'EDA reste minimale : elle couvre la distribution des classes et les statistiques descriptives, mais pas encore une analyse approfondie des corrélations, anomalies et différences entre trafic bénin et attaques.

### 3. Modélisation IA

Le dépôt prévoit les modèles demandés :

- Random Forest pour la classification supervisée ;
- XGBoost pour la classification supervisée et le tuning léger ;
- Isolation Forest entraîné sur trafic bénin ;
- Random Forest multi-classe pour les familles d'attaques retenues.

L'AutoEncoder est absent, mais il était optionnel dans le cahier des charges. Les notebooks de modélisation ne fournissent pas de résultats exécutés ou de modèles entraînés versionnés : cette phase est implémentée, mais pas validée expérimentalement.

### 4. Baseline par règles et comparaison

La baseline utilise des règles seuils sur des caractéristiques de flux, notamment débits, paquets et drapeaux SYN. Elle respecte l'alternative « Suricata ou règles seuils simples » indiquée dans le stage.

Le notebook de comparaison prévoit les prédictions des règles, Random Forest, XGBoost et Isolation Forest, avec matrices de confusion, FPR, précision, rappel, F1-score et courbes ROC. Aucun tableau final ne démontre toutefois le nombre de faux positifs, vrais positifs, volume d'alertes ou le gain ML par rapport aux règles. L'objectif principal, une réduction mesurable des faux positifs, reste donc non démontré.

### 5. Intégration SIEM

Le projet inclut Docker Compose pour Elasticsearch/Kibana et un script d'export batch des prédictions vers l'index `soc-alerts-demo`. Cette partie répond à l'idée d'une intégration minimale, mais aucun data view, dashboard, export Kibana ou capture d'écran n'est présent.

### 6. Qualité logicielle et reproductibilité

Des tests unitaires existent pour le nettoyage, les labels et les règles. Une configuration GitHub Actions prévoit le linting, les tests et une vérification de syntaxe des notebooks. Les dépendances sont listées dans `requirements.txt`.

Pour une reproductibilité effective, il reste à exécuter le pipeline dans un environnement Python cohérent et à conserver les figures et résultats générés dans les livrables.

## Livrables : état constaté

| Livrable attendu | État |
|---|---|
| Rapport de 5 à 10 pages | Absent |
| Notebooks documentés | Présents ; les notebooks de modélisation/évaluation ne montrent pas de résultats exécutés |
| Comparaison chiffrée ML vs règles | Absente |
| Démonstration Kibana statique | Infrastructure présente, dashboard absent |
| Présentation orale | Absente |

## Avancement global estimé

| Domaine | Avancement estimé |
|---|---:|
| Structure et environnement du projet | 80 % |
| Prétraitement et préparation des données | 70 % |
| Développement des modèles | 60 % |
| Évaluation comparative | 30 % |
| Intégration Kibana | 25 % |
| Rapport et soutenance | 0 % |
| **Projet dans son ensemble** | **environ 45 %** |

Cette estimation distingue le code disponible de la validation effective : la structure du prototype est avancée, mais les résultats et les livrables de restitution restent majoritairement à faire.

## Priorités pour terminer le projet

1. Exécuter le pipeline complet : EDA, prétraitement, modèles supervisés, Isolation Forest et comparaison.
2. Produire un tableau de résultats avec FP, TP, FPR, précision, rappel, F1-score, ROC-AUC et volume d'alertes pour chaque approche.
3. Interpréter les résultats par famille d'attaque et quantifier explicitement la réduction des faux positifs par rapport aux règles.
4. Indexer les prédictions et créer un dashboard Kibana avec alertes, modèles et catégories d'attaque.
5. Conserver les graphiques, le tableau comparatif et une capture/export du dashboard dans `reports/`.
6. Rédiger le rapport final et préparer la présentation, incluant les limites de CICIDS2017 et du protocole d'évaluation.

## Conclusion

Le projet a dépassé le stade d'idée : les composants nécessaires au prototype sont présents. Il reste toutefois à produire les expériences, comparer objectivement les approches, démontrer le dashboard et rédiger la restitution. La priorité n'est plus d'ajouter des modèles, mais d'obtenir des résultats fiables et de les présenter clairement par rapport à la problématique de réduction des faux positifs.
