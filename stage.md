---
title: "Stage de spécialité 2CS"
author: "ENAGEO - Entreprise Nationale de Géophysique"
geometry:
  - top=0.8in
  - bottom=0.8in
  - left=0.8in
  - right=0.8in
fontsize: 14pt
---

**Titre du Stage:** Classification et détection d'anomalies pour la réduction des faux positifs dans un SOC : étude comparative Machine Learning vs détection par règles, avec intégration à un tableau de bord SIEM
(Prototype sur le dataset CICIDS2017)

## Problématique
Les SOC traditionnels génèrent un grand volume d'alertes, dont une majorité sont des faux positifs. Cette surcharge peut entraîner la fatigue des analystes et un temps de réponse élevé. Le défi est d'évaluer dans quelle mesure des modèles de Machine Learning peuvent classer les alertes de manière plus précise qu'une détection par règles classique, sur un périmètre réalisable en un mois de stage.

## Objectifs :
1. Analyser les données du dataset CICIDS2017 (flux réseau étiquetés, trafic bénin et types d'attaques).
2. Appliquer des modèles de Machine Learning pour :
   - Classifier les alertes (faux positifs / vrais positifs) via apprentissage supervisé.
   - Détecter des comportements suspects via apprentissage non supervisé (anomalies).
3. Évaluer les performances des modèles comparées à une détection par règles (Suricata ou règles seuils).
4. Proposer une intégration minimale dans un tableau de bord SIEM (Kibana).
5. Proposer une visualisation des menaces détectées.

## Technologies & Outils :
- Langages : Python
- ML : Scikit-learn, XGBoost (option AutoEncoder léger en bonus avec TensorFlow/PyTorch)
- Visualisation SIEM : Elasticsearch, Kibana
- Référence de détection par règles : Suricata (jeu de règles public) ou règles seuils simples
- Dataset : CICIDS2017 (un seul dataset)

## Étapes du projet :
### Phase 1 : Étude & Prétraitement
- Récupération et nettoyage du dataset CICIDS2017.
- Analyse statistique, gestion du déséquilibre des classes, normalisation.

### Phase 2 : Développement IA
- Entraînement de modèles supervisés (Random Forest, XGBoost) pour la classification des alertes.
- Entraînement d'un modèle non supervisé (Isolation Forest, + option AutoEncoder) pour la détection d'anomalies.
- Validation croisée, tuning léger des hyperparamètres.

### Phase 3 : Évaluation comparative
- Comparaison avec une détection par règles (Suricata ou règles seuils).
- Taux de faux positifs / vrais positifs.
- Courbe ROC, précision, rappel, F1-score.

### Phase 4 : Intégration & Restitution
- Export des prédictions du modèle vers un index Kibana.
- Construction d'un tableau de bord de visualisation des alertes.
- Rédaction du rapport et préparation de la soutenance.

## Méthodologie
- Collecte et prétraitement des données (dataset CICIDS2017 uniquement)
- Exploration des données : analyse statistique, visualisation, sélection de caractéristiques
- Modélisation IA :
  - Apprentissage supervisé (Random Forest, XGBoost)
  - Apprentissage non supervisé (Isolation Forest, AutoEncoder léger en option)
- Évaluation : précision, rappel, F1-score, taux de faux positifs, courbe ROC
- Prototype final : export batch vers un tableau de bord Kibana (pas de pipeline temps réel)

## Résultats attendus :
- Réduction mesurable du volume de faux positifs sur le dataset de test
- Comparaison chiffrée ML vs détection par règles
- Démonstration sur dataset via un tableau de bord Kibana

## Livrables :
- Rapport concis (5 à 10 pages : étude, méthode, résultats, limites, perspectives)
- Notebook Jupyter documenté (prétraitement, entraînement, évaluation)
- Démonstration via tableau de bord Kibana (statique, sur échantillon de test)
- Présentation orale du projet

## Perspectives futures (non implémentées) :
- Intégration à MISP pour enrichissement des alertes
- Utilisation d'un SOAR pour automatiser la réponse
- Application de NLP pour l'analyse de journaux en texte libre
- Pipeline temps réel et modèles séquentiels (RNN/LSTM)
