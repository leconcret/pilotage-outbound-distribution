-- ==========================================================================
-- Requêtes de calcul des KPI outbound (SQLite)
-- Chaque requête commence par une ligne « -- @kpi: titre » :
-- le script src/charger_sqlite.py s'en sert pour les exécuter une par une.
-- ==========================================================================

-- @kpi: 1. OTIF global (On Time In Full)
WITH statut AS (
    SELECT c.num_commande,
           CASE WHEN c.date_livraison_reelle <= c.date_livraison_promise THEN 1 ELSE 0 END AS a_l_heure,
           CASE WHEN MIN(CASE WHEN l.qte_livree_cartons = l.qte_commandee_cartons THEN 1 ELSE 0 END) = 1
                THEN 1 ELSE 0 END AS complete
    FROM commandes c
    JOIN lignes_commande l ON l.num_commande = c.num_commande
    GROUP BY c.num_commande
)
SELECT COUNT(*)                                       AS nb_commandes,
       ROUND(100.0 * AVG(a_l_heure), 1)               AS on_time_pct,
       ROUND(100.0 * AVG(complete), 1)                AS in_full_pct,
       ROUND(100.0 * AVG(a_l_heure * complete), 1)    AS otif_pct
FROM statut;

-- @kpi: 2. OTIF par mois
WITH statut AS (
    SELECT c.num_commande,
           substr(c.date_commande, 1, 7) AS mois,
           CASE WHEN c.date_livraison_reelle <= c.date_livraison_promise THEN 1 ELSE 0 END AS a_l_heure,
           MIN(CASE WHEN l.qte_livree_cartons = l.qte_commandee_cartons THEN 1 ELSE 0 END) AS complete
    FROM commandes c
    JOIN lignes_commande l ON l.num_commande = c.num_commande
    GROUP BY c.num_commande
)
SELECT mois,
       COUNT(*)                                       AS nb_commandes,
       ROUND(100.0 * AVG(a_l_heure), 1)               AS on_time_pct,
       ROUND(100.0 * AVG(complete), 1)                AS in_full_pct,
       ROUND(100.0 * AVG(a_l_heure * complete), 1)    AS otif_pct
FROM statut
GROUP BY mois
ORDER BY mois;

-- @kpi: 3. Taux de service par famille de produits
SELECT p.famille,
       SUM(l.qte_commandee_cartons)                                          AS cartons_commandes,
       SUM(l.qte_livree_cartons)                                             AS cartons_livres,
       ROUND(100.0 * SUM(l.qte_livree_cartons) / SUM(l.qte_commandee_cartons), 2) AS taux_service_pct
FROM lignes_commande l
JOIN produits p ON p.code_produit = l.code_produit
GROUP BY p.famille
UNION ALL
SELECT 'TOTAL',
       SUM(qte_commandee_cartons),
       SUM(qte_livree_cartons),
       ROUND(100.0 * SUM(qte_livree_cartons) / SUM(qte_commandee_cartons), 2)
FROM lignes_commande
ORDER BY taux_service_pct;

-- @kpi: 4. Motifs d'écart (lignes livrées incomplètes)
SELECT motif_ecart,
       COUNT(*)                                           AS nb_lignes,
       SUM(qte_commandee_cartons - qte_livree_cartons)    AS cartons_manquants
FROM lignes_commande
WHERE motif_ecart IS NOT NULL AND motif_ecart <> ''
GROUP BY motif_ecart
ORDER BY cartons_manquants DESC;

-- @kpi: 5. Taux de remplissage par type de camion
SELECT type_camion,
       COUNT(*)                                                       AS nb_camions,
       ROUND(AVG(palettes_chargees), 1)                               AS palettes_moyennes,
       ROUND(100.0 * SUM(palettes_chargees) / SUM(capacite_palettes), 1) AS remplissage_pct
FROM expeditions
GROUP BY type_camion
UNION ALL
SELECT 'TOTAL', COUNT(*), ROUND(AVG(palettes_chargees), 1),
       ROUND(100.0 * SUM(palettes_chargees) / SUM(capacite_palettes), 1)
FROM expeditions;

-- @kpi: 6. Départs en retard (> 15 min) par transporteur
SELECT t.nom_transporteur,
       COUNT(*) AS nb_camions,
       SUM(CASE WHEN (julianday(e.heure_depart_reelle) - julianday(e.heure_depart_prevue)) * 1440 > 15
                THEN 1 ELSE 0 END) AS departs_en_retard,
       ROUND(100.0 * AVG(CASE WHEN (julianday(e.heure_depart_reelle) - julianday(e.heure_depart_prevue)) * 1440 > 15
                              THEN 1 ELSE 0 END), 1) AS retard_pct,
       ROUND(100.0 * AVG(CASE WHEN julianday(e.heure_arrivee_camion) - julianday(e.heure_arrivee_prevue) > 15.0 / 1440
                              THEN 1 ELSE 0 END), 1) AS arrivee_tardive_pct
FROM expeditions e
JOIN transporteurs t ON t.code_transporteur = e.code_transporteur
GROUP BY t.nom_transporteur
ORDER BY retard_pct DESC;

-- @kpi: 7. Départs en retard et occupation des quais par jour de la semaine
WITH par_jour AS (
    SELECT date_expedition,
           CAST(strftime('%w', date_expedition) AS INTEGER) AS num_jour,
           COUNT(*) AS nb_camions,
           SUM(CASE WHEN (julianday(heure_depart_reelle) - julianday(heure_depart_prevue)) * 1440 > 15
                    THEN 1 ELSE 0 END) AS en_retard,
           SUM((julianday(heure_depart_reelle) - julianday(heure_debut_chargement)) * 1440) AS minutes_a_quai
    FROM expeditions
    GROUP BY date_expedition
)
SELECT CASE num_jour WHEN 1 THEN '1-Lundi' WHEN 2 THEN '2-Mardi' WHEN 3 THEN '3-Mercredi'
                     WHEN 4 THEN '4-Jeudi' WHEN 5 THEN '5-Vendredi' END AS jour,
       ROUND(AVG(nb_camions), 1)                                         AS camions_par_jour,
       ROUND(100.0 * SUM(en_retard) / SUM(nb_camions), 1)                AS retard_pct,
       ROUND(100.0 * AVG(minutes_a_quai) /
             ((SELECT COUNT(*) FROM quais) * (SELECT MAX(duree_ouverture_min) FROM quais)), 1) AS occupation_quais_pct
FROM par_jour
GROUP BY num_jour
ORDER BY jour;

-- @kpi: 8. Pareto des causes de retard au départ
WITH causes AS (
    SELECT cause_retard, COUNT(*) AS nb
    FROM expeditions
    WHERE cause_retard IS NOT NULL AND cause_retard <> ''
    GROUP BY cause_retard
)
SELECT cause_retard,
       nb,
       ROUND(100.0 * nb / SUM(nb) OVER (), 1)                                     AS part_pct,
       ROUND(100.0 * SUM(nb) OVER (ORDER BY nb DESC) / SUM(nb) OVER (), 1)        AS cumul_pct
FROM causes
ORDER BY nb DESC;