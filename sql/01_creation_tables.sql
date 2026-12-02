-- ==========================================================================
-- Création des tables du centre de distribution (SQLite)
-- Modèle en étoile : 4 dimensions, 3 tables de faits
-- ==========================================================================

DROP TABLE IF EXISTS lignes_commande;
DROP TABLE IF EXISTS commandes;
DROP TABLE IF EXISTS expeditions;
DROP TABLE IF EXISTS clients;
DROP TABLE IF EXISTS produits;
DROP TABLE IF EXISTS transporteurs;
DROP TABLE IF EXISTS quais;

-- ---------- Dimensions ----------
CREATE TABLE clients (
    code_client            TEXT PRIMARY KEY,
    nom_client             TEXT NOT NULL,
    type_client            TEXT NOT NULL,
    ville                  TEXT NOT NULL,
    region                 TEXT NOT NULL,
    delai_transport_jours  INTEGER NOT NULL
);

CREATE TABLE produits (
    code_produit         TEXT PRIMARY KEY,
    designation          TEXT NOT NULL,
    famille              TEXT NOT NULL,
    cartons_par_palette  INTEGER NOT NULL,
    poids_carton_kg      REAL,
    prix_carton_fcfa     INTEGER
);

CREATE TABLE transporteurs (
    code_transporteur             TEXT PRIMARY KEY,
    nom_transporteur              TEXT NOT NULL,
    taux_ponctualite_contractuel  REAL,
    retard_moyen_min              INTEGER
);

CREATE TABLE quais (
    code_quai            TEXT PRIMARY KEY,
    zone                 TEXT,
    heure_ouverture      TEXT,
    heure_fermeture      TEXT,
    duree_ouverture_min  INTEGER NOT NULL
);

-- ---------- Faits ----------
CREATE TABLE expeditions (
    num_expedition          TEXT PRIMARY KEY,
    date_expedition         TEXT NOT NULL,   -- AAAA-MM-JJ
    region_destination      TEXT NOT NULL,
    code_transporteur       TEXT NOT NULL REFERENCES transporteurs(code_transporteur),
    type_camion             TEXT NOT NULL,
    capacite_palettes       INTEGER NOT NULL,
    palettes_chargees       REAL NOT NULL,
    nb_commandes            INTEGER NOT NULL,
    code_quai               TEXT NOT NULL REFERENCES quais(code_quai),
    heure_arrivee_prevue    TEXT,            -- AAAA-MM-JJ HH:MM
    heure_arrivee_camion    TEXT,
    heure_debut_chargement  TEXT,
    heure_fin_chargement    TEXT,
    heure_depart_prevue     TEXT NOT NULL,
    heure_depart_reelle     TEXT NOT NULL,
    cause_retard            TEXT
);

CREATE TABLE commandes (
    num_commande            TEXT PRIMARY KEY,
    code_client             TEXT NOT NULL REFERENCES clients(code_client),
    date_commande           TEXT NOT NULL,
    date_expedition_prevue  TEXT NOT NULL,
    date_livraison_promise  TEXT NOT NULL,
    priorite                TEXT NOT NULL,
    num_expedition          TEXT REFERENCES expeditions(num_expedition),
    date_livraison_reelle   TEXT
);

CREATE TABLE lignes_commande (
    num_commande           TEXT NOT NULL REFERENCES commandes(num_commande),
    code_produit           TEXT NOT NULL REFERENCES produits(code_produit),
    qte_commandee_cartons  INTEGER NOT NULL,
    qte_livree_cartons     INTEGER NOT NULL,
    motif_ecart            TEXT,
    PRIMARY KEY (num_commande, code_produit)
);

CREATE INDEX idx_commandes_expedition ON commandes(num_expedition);
CREATE INDEX idx_expeditions_date ON expeditions(date_expedition);