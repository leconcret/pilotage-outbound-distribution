# Pilotage des opérations outbound d'un centre de distribution

> Projet personnel d'analyse logistique de bout en bout : données synthétiques générées en Python, KPI calculés en SQL, tableau de bord Power BI (Power Query, modèle en étoile, DAX) et analyse des causes racines (5 pourquoi).

![Synthèse](captures/01_synthese.png)

## Le problème métier

Un centre de distribution expédie chaque jour des commandes vers 120 clients (grande distribution, distributeurs, grossistes) dans 10 villes de Côte d'Ivoire. Sur 6 mois (juin à novembre 2026), le coordinateur outbound doit répondre à quatre questions :

1. Les commandes sont-elles livrées **à temps et complètes** ?
2. Pourquoi les **camions partent-ils en retard** ?
3. Les **quais** et les **camions** sont-ils bien utilisés ?
4. Quelles **actions** prioriser ?

## Résultats clés

| KPI | Résultat | Objectif | Constat |
| --- | --- | --- | --- |
| **OTIF** (On Time In Full) | **82,8 %** | ≥ 95 % | 12 points sous l'objectif, chute à **69,4 % en octobre** |
| On Time | 92,6 % | ≥ 95 % | Retards concentrés sur un transporteur et le lundi |
| In Full | 89,4 % | ≥ 98 % | Ruptures sur la famille **Culinaire** en octobre |
| Taux de service | 98,96 % | ≥ 98 % | Culinaire à 96,93 %, les autres familles au-dessus de 99,4 % |
| Taux de remplissage camions | 84,3 % | ≥ 90 % | Porteurs à 63 %, fourgons à 58 % |
| Départs en retard (> 15 min) | 15,1 % | ≤ 5 % | **Rapid Cargo CI : 30,3 %**, lundi : 21,9 % |

![Transport et quais](captures/02_transport_quais.png)

### Trois causes racines identifiées

| Problème | Cause racine | Action proposée |
| --- | --- | --- |
| Chute de l'OTIF en octobre (69,4 %) | Rupture d'approvisionnement sur la famille Culinaire (22 % des lignes culinaires en rupture en octobre, contre moins de 1 % les autres mois) | Stock de sécurité sur les références culinaires, alerte de couverture de stock |
| 30,3 % de départs en retard chez Rapid Cargo CI | Présentation tardive des camions au quai (30 % d'arrivées tardives contre 3 à 9 % pour les autres) | Revue de performance, pénalités contractuelles, réallocation des volumes |
| Pic de retards le lundi (21,9 %) | Report des commandes du vendredi et du samedi : 17,7 camions le lundi contre 12,5 le mercredi | Lissage des créneaux, renfort d'équipe de préparation le lundi matin |

Le détail de chaque analyse est dans [docs/analyse_5_pourquoi.md](docs/analyse_5_pourquoi.md).

## Démarche

```
Python (génération)  →  CSV  →  SQL (contrôle des KPI)
                              ↘  Power BI (Power Query → modèle en étoile → DAX → tableau de bord)
```

1. **Données** – `src/generer_donnees.py` génère 7 tables reproductibles (graine fixe) : 9 222 commandes, 49 176 lignes, 1 877 expéditions. Trois anomalies réalistes y sont injectées pour être découvertes par l'analyse.
2. **SQL** – `sql/01_creation_tables.sql` crée le modèle avec clés primaires et étrangères ; `sql/02_kpi.sql` calcule 8 KPI (OTIF, taux de service, remplissage, retards par transporteur et par jour, Pareto des causes).
3. **Power BI** –
   - **Power Query** : paramètre de dossier, fonction de lecture réutilisable, typage explicite (`en-US`), valeurs vides converties en `null` ;
   - **Modèle en étoile** : 3 tables de faits (Commandes, LignesCommande, Expeditions), 5 dimensions dont une table Calendrier marquée comme table de dates ;
   - **18 mesures DAX** : OTIF, On Time, In Full, taux de service, remplissage, retards, occupation des quais ;
   - **Validation croisée** : chaque KPI Power BI est identique au résultat SQL.
4. **Analyse** – méthode des 5 pourquoi sur les trois écarts majeurs.

## Contenu du dépôt

```
pilotage-outbound-distribution/
├── data/        7 fichiers CSV synthétiques
├── docs/        Analyse 5 pourquoi
├── sql/         Création des tables et requêtes KPI (SQLite)
├── src/         Génération des données, chargement SQLite
├── powerbi/     Projet Power BI au format .pbip (modèle TMDL, rapport PBIR)
├── captures/    Captures du tableau de bord
└── excel/       Analyse Excel (à venir)
```

## Reproduire le projet

```bash
git clone https://github.com/leconcret/pilotage-outbound-distribution.git
c