# Pilotage des opérations outbound d'un centre de distribution

> Projet personnel d'analyse logistique : données synthétiques, KPI outbound en SQL et Python, tableau de bord Power BI, analyse Excel et démarche 5 pourquoi.

**Statut :** en cours de réalisation (objectif : décembre 2026)

---

## Contexte

Un centre de distribution expédie chaque jour des commandes vers des clients (distributeurs, grossistes, grande distribution). Le coordinateur outbound doit savoir chaque matin :

- si les commandes sont livrées **à temps et complètes** ;
- si les **quais de chargement** sont bien utilisés ;
- si les **camions partent bien remplis** ;
- où se trouvent les causes des retards, et comment les corriger.

Ce projet reproduit ce pilotage de bout en bout, sur des données entièrement synthétiques.

## KPI suivis

| KPI | Définition | Objectif indicatif |
| --- | --- | --- |
| OTIF (On Time In Full) | Part des commandes livrées à la date promise **et** en quantité complète | ≥ 95 % |
| Taux de service | Quantité livrée / quantité commandée | ≥ 98 % |
| Taux d'occupation des quais | Temps de chargement / temps d'ouverture des quais | 75–85 % |
| Taux de remplissage camions | Palettes chargées / capacité du camion | ≥ 90 % |
| Retards de départ | Part des camions partis après l'heure planifiée | ≤ 5 % |

## Contenu du dépôt

```
pilotage-outbound-distribution/
├── data/        Données synthétiques (CSV) et dictionnaire de données
├── sql/         Création des tables et requêtes de calcul des KPI
├── src/         Scripts Python : génération des données, calculs, contrôles
├── powerbi/     Projet Power BI (.pbip) : Power Query, modèle, mesures DAX
├── excel/       Analyse Excel : tableaux croisés, Pareto des causes de retard
├── docs/        Méthodologie, définitions des KPI, analyse 5 pourquoi
└── captures/    Captures d'écran du tableau de bord
```

## Outils

- **Python** (pandas, numpy) : génération des données et calcul des KPI
- **SQL** : modèle de données et requêtes KPI
- **Power BI** : Power Query, modèle en étoile, DAX, tableau de bord
- **Excel** : analyse complémentaire et Pareto
- **5 pourquoi** : analyse des causes racines des retards

## Aperçu du tableau de bord

_Captures à venir dans le dossier `captures/`._

## Avertissement

Toutes les données sont **synthétiques** et générées par script. Elles ne proviennent d'aucune entreprise réelle. Ce projet est personnel et n'est affilié à aucune entreprise.

## Auteur

**ANON AMONCOU DIOM Sébastien** – [github.com/leconcret](https://github.com/leconcret)