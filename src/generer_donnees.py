"""
Génération des données synthétiques d'un centre de distribution (flux outbound).

Produit 7 fichiers CSV dans le dossier data/ :
    clients.csv, produits.csv, transporteurs.csv, quais.csv   (dimensions)
    commandes.csv, lignes_commande.csv, expeditions.csv       (faits)

Toutes les données sont fictives. Le générateur est reproductible (graine fixe) :
relancer le script redonne exactement les mêmes fichiers.

Usage :
    python src/generer_donnees.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Paramètres
# --------------------------------------------------------------------------
GRAINE = 2026
DATE_DEBUT = "2026-06-01"
DATE_FIN = "2026-11-30"
COMMANDES_PAR_JOUR = 55          # moyenne un jour ordinaire
NB_QUAIS = 5
DOSSIER_SORTIE = Path(__file__).resolve().parent.parent / "data"

rng = np.random.default_rng(GRAINE)


# --------------------------------------------------------------------------
# 1. Dimensions
# --------------------------------------------------------------------------
def creer_produits() -> pd.DataFrame:
    """60 références de produits alimentaires génériques (aucune marque réelle)."""
    familles = {
        "Boissons en poudre": ["Chocolat en poudre 400 g", "Chocolat en poudre 1 kg", "Café soluble 50 g",
                               "Café soluble 200 g", "Boisson maltée 400 g", "Boisson maltée 900 g",
                               "Café 3-en-1 (boîte de 20)", "Chocolat en poudre sachet 20 g (x50)"],
        "Produits laitiers": ["Lait en poudre 400 g", "Lait en poudre 900 g", "Lait en poudre 2,5 kg",
                              "Lait concentré sucré 397 g", "Lait concentré non sucré 410 g",
                              "Lait en poudre sachet 25 g (x50)", "Lait infantile 1er âge 400 g",
                              "Lait infantile 2e âge 400 g"],
        "Céréales": ["Céréales petit-déjeuner 375 g", "Céréales petit-déjeuner 750 g", "Céréales infantiles blé 400 g",
                     "Céréales infantiles riz 400 g", "Flocons d'avoine 500 g", "Barres céréales (x6)",
                     "Céréales chocolatées 330 g", "Muesli 500 g"],
        "Culinaire": ["Cubes bouillon poulet (x100)", "Cubes bouillon boeuf (x100)", "Cubes bouillon crevette (x100)",
                      "Assaisonnement en poudre 1 kg", "Sauce tomate concentrée 400 g", "Purée de tomate 70 g (x50)",
                      "Bouillon en poudre 900 g", "Cubes bouillon épicés (x100)", "Mayonnaise 475 g",
                      "Moutarde 370 g", "Vinaigre 1 L", "Huile végétale 1 L"],
        "Confiserie": ["Bonbons menthe (x100)", "Bonbons fruits (x100)", "Gaufrettes chocolat (x24)",
                       "Biscuits chocolat (x24)", "Biscuits lait (x24)", "Tablette chocolat 100 g (x20)",
                       "Barre chocolatée (x24)", "Sucettes (x50)"],
        "Eaux et boissons": ["Eau minérale 0,5 L (x12)", "Eau minérale 1,5 L (x6)", "Eau minérale 5 L",
                             "Jus d'orange 1 L (x6)", "Boisson lactée 200 ml (x24)", "Boisson cacaotée 180 ml (x24)",
                             "Jus multifruits 1 L (x6)", "Eau gazeuse 1 L (x6)"],
        "Nutrition": ["Petits pots fruits (x12)", "Petits pots légumes (x12)", "Compléments nutritionnels 400 g",
                      "Farine infantile 250 g", "Boisson protéinée 400 g", "Barres nutritionnelles (x12)",
                      "Céréales seniors 400 g", "Lait de croissance 800 g"],
    }
    # cartons par palette selon la famille (les eaux et le culinaire sont plus denses en palettes)
    colisage = {"Boissons en poudre": 80, "Produits laitiers": 70, "Céréales": 60, "Culinaire": 90,
                "Confiserie": 75, "Eaux et boissons": 50, "Nutrition": 65}
    lignes = []
    n = 1
    for famille, articles in familles.items():
        for designation in articles:
            lignes.append({
                "code_produit": f"SKU{n:03d}",
                "designation": designation,
                "famille": famille,
                "cartons_par_palette": int(colisage[famille] + rng.integers(-10, 11)),
                "poids_carton_kg": round(float(rng.uniform(4, 14)), 1),
                "prix_carton_fcfa": int(round(rng.uniform(6_000, 45_000), -2)),
            })
            n += 1
    return pd.DataFrame(lignes)


def creer_clients() -> pd.DataFrame:
    """120 clients répartis en Côte d'Ivoire, avec le délai de transport depuis le centre."""
    villes = [  # ville, région, délai de transport en jours, poids dans le portefeuille
        ("Abidjan", "Abidjan", 0, 0.42), ("Bingerville", "Abidjan", 0, 0.04), ("Grand-Bassam", "Sud", 1, 0.05),
        ("Yamoussoukro", "Centre", 1, 0.09), ("Bouaké", "Centre", 1, 0.11), ("Daloa", "Centre-Ouest", 1, 0.07),
        ("San-Pédro", "Sud-Ouest", 1, 0.08), ("Korhogo", "Nord", 2, 0.07), ("Man", "Ouest", 2, 0.04),
        ("Abengourou", "Est", 1, 0.03),
    ]
    types = [("Grande distribution", 0.15), ("Distributeur", 0.25),
             ("Grossiste", 0.35), ("Semi-grossiste", 0.25)]
    prefixes = {"Grande distribution": ["Hyper", "Super", "Marché"], "Distributeur": ["Distri", "Dépôt", "Négoce"],
                "Grossiste": ["Ets", "Comptoir", "Grossiste"], "Semi-grossiste": ["Boutique", "Magasin", "Alimentation"]}
    noms = ["Kouassi", "Konan", "Traoré", "Bamba", "Coulibaly", "Koné", "Ouattara", "N'Guessan", "Diabaté",
            "Yao", "Kouamé", "Touré", "Diallo", "Assi", "Brou", "Aka", "Kacou", "Sangaré", "Fofana", "Soro"]
    lignes = []
    for i in range(1, 121):
        v = villes[rng.choice(len(villes), p=[x[3] for x in villes])]
        t = types[rng.choice(len(types), p=[x[1] for x in types])]
        lignes.append({
            "code_client": f"CL{i:03d}",
            "nom_client": f"{rng.choice(prefixes[t[0]])} {rng.choice(noms)} {v[0]}",
            "type_client": t[0],
            "ville": v[0],
            "region": v[1],
            "delai_transport_jours": v[2],
        })
    return pd.DataFrame(lignes)


def creer_transporteurs() -> pd.DataFrame:
    """6 transporteurs. TRP04 est volontairement le moins fiable (cause racine à découvrir)."""
    return pd.DataFrame([
        # code, nom, fiabilité de présentation à l'heure, retard moyen quand il est en retard (minutes)
        ("TRP01", "Trans Lagune Express", 0.94, 45),
        ("TRP02", "Ivoire Fret Services", 0.92, 50),
        ("TRP03", "Savane Logistique", 0.90, 60),
        ("TRP04", "Rapid Cargo CI", 0.68, 150),
        ("TRP05", "Comoé Transport", 0.91, 55),
        ("TRP06", "Golfe Routier", 0.93, 40),
    ], columns=["code_transporteur", "nom_transporteur", "taux_ponctualite_contractuel", "retard_moyen_min"])


def creer_quais() -> pd.DataFrame:
    """5 quais de chargement ouverts de 6 h à 20 h (14 h par jour)."""
    return pd.DataFrame({
        "code_quai": [f"Q{i}" for i in range(1, NB_QUAIS + 1)],
        "zone": ["Ambiant"] * (NB_QUAIS - 1) + ["Sec lourd"],
        "heure_ouverture": ["06:00"] * NB_QUAIS,
        "heure_fermeture": ["20:00"] * NB_QUAIS,
        "duree_ouverture_min": [840] * NB_QUAIS,
    })


TYPES_CAMIONS = [  # type, capacité en palettes, part de la flotte
    ("Semi-remorque 33 pal.", 33, 0.45),
    ("Porteur 19 pal.", 19, 0.40),
    ("Fourgon 8 pal.", 8, 0.15),
]


# --------------------------------------------------------------------------
# 2. Commandes et lignes de commande
# --------------------------------------------------------------------------
def jours_ouvres() -> pd.DatetimeIndex:
    jours = pd.date_range(DATE_DEBUT, DATE_FIN, freq="D")
    return jours[jours.dayofweek < 6]  # lundi à samedi


def facteur_activite(jour: pd.Timestamp) -> float:
    """Saisonnalité : lundi chargé, samedi calme, pic de rentrée (septembre) et pré-fêtes (fin novembre)."""
    f = {0: 1.35, 1: 1.05, 2: 1.0, 3: 1.0, 4: 1.1, 5: 0.55}[jour.dayofweek]
    if jour.month == 9:
        f *= 1.25
    if jour.month == 11 and jour.day >= 15:
        f *= 1.20
    return f


def creer_commandes(clients, produits):
    commandes, lignes = [], []
    n_cmd = 1
    for jour in jours_ouvres():
        nb = rng.poisson(COMMANDES_PAR_JOUR * facteur_activite(jour))
        for _ in range(nb):
            cl = clients.iloc[rng.integers(len(clients))]
            gros = cl["type_client"] in ("Grande distribution", "Distributeur")
            # expédition prévue le jour ouvré suivant (pas d'expédition le week-end)
            date_exp = jour + pd.Timedelta(days=1)
            while date_exp.dayofweek >= 5:
                date_exp += pd.Timedelta(days=1)
            date_promise = date_exp + pd.Timedelta(days=int(cl["delai_transport_jours"]))
            while date_promise.dayofweek == 6:  # pas de livraison le dimanche
                date_promise += pd.Timedelta(days=1)
            id_cmd = f"CMD{n_cmd:05d}"
            commandes.append({
                "num_commande": id_cmd,
                "code_client": cl["code_client"],
                "date_commande": jour.date(),
                "date_expedition_prevue": date_exp.date(),
                "date_livraison_promise": date_promise.date(),
                "priorite": "Haute" if (gros and rng.random() < 0.35) else "Normale",
            })
            nb_lignes = int(rng.integers(4, 12) if gros else rng.integers(2, 7))
            for sku in rng.choice(produits["code_produit"], size=nb_lignes, replace=False):
                p = produits.loc[produits["code_produit"] == sku].iloc[0]
                base = rng.integers(15, 120) if gros else rng.integers(5, 45)
                lignes.append({"num_commande": id_cmd, "code_produit": sku,
                               "famille": p["famille"], "qte_commandee_cartons": int(base)})
            n_cmd += 1
    return pd.DataFrame(commandes), pd.DataFrame(lignes)


def appliquer_ecarts_de_livraison(lignes, commandes):
    """Quantités livrées : ruptures (culinaire en octobre), erreurs de préparation, avaries."""
    lignes = lignes.merge(commandes[["num_commande", "date_commande"]], on="num_commande")
    mois = pd.to_datetime(lignes["date_commande"]).dt.month
    p_rupture = np.where((lignes["famille"] == "Culinaire") & (mois == 10), 0.22, 0.006)
    tirage = rng.random(len(lignes))
    motif = np.full(len(lignes), "", dtype=object)
    motif[tirage < p_rupture] = "Rupture de stock"
    reste = (motif == "")
    tirage2 = rng.random(len(lignes))
    motif[reste & (tirage2 < 0.006)] = "Erreur de préparation"
    motif[reste & (tirage2 >= 0.006) & (tirage2 < 0.009)] = "Avarie au chargement"

    qte = lignes["qte_commandee_cartons"].to_numpy()
    taux = np.where(motif == "Rupture de stock", rng.uniform(0.0, 0.6, len(qte)),
                    np.where(motif != "", rng.uniform(0.7, 0.95, len(qte)), 1.0))
    livree = np.floor(qte * taux).astype(int)
    lignes["qte_livree_cartons"] = livree
    lignes["motif_ecart"] = motif
    return lignes.drop(columns=["date_commande", "famille"])


# --------------------------------------------------------------------------
# 3. Expéditions (camions) et livraisons
# --------------------------------------------------------------------------
def creer_expeditions(commandes, lignes, clients, produits, transporteurs):
    # palettes par commande (fraction de palette, arrondie au demi supérieur)
    l = lignes.merge(produits[["code_produit", "cartons_par_palette"]], on="code_produit")
    l["palettes"] = l["qte_livree_cartons"] / l["cartons_par_palette"]
    pal = l.groupby("num_commande")["palettes"].sum()
    cmd = commandes.merge(clients[["code_client", "region", "delai_transport_jours"]], on="code_client")
    cmd["palettes"] = cmd["num_commande"].map(pal).fillna(0)
    cmd["palettes"] = np.maximum(0.5, np.ceil(cmd["palettes"] * 2) / 2)

    cmd["date_exp_planifiee"] = pd.to_datetime(cmd["date_expedition_prevue"])

    trp_codes = transporteurs["code_transporteur"].tolist()
    trp_poids = np.array([0.22, 0.20, 0.16, 0.18, 0.12, 0.12])
    fiab = transporteurs.set_index("code_transporteur")["taux_ponctualite_contractuel"]
    retard_moy = transporteurs.set_index("code_transporteur")["retard_moyen_min"]

    expeditions, affectation = [], {}
    n_exp = 1
    for (jour, region), grp in cmd.sort_values(["priorite", "palettes"], ascending=[True, False]) \
                                  .groupby(["date_exp_planifiee", "region"], sort=True):
        # remplissage glouton des camions, en choisissant le type de camion selon le volume restant
        restant = grp[["num_commande", "palettes"]].values.tolist()
        while restant:
            vol = sum(p for _, p in restant)
            if vol >= 26:
                type_c, cap = TYPES_CAMIONS[0][:2]
            elif vol >= 12:
                type_c, cap = TYPES_CAMIONS[1][:2]
            else:
                # une partie des petits volumes part quand même en porteur : sous-remplissage
                type_c, cap = TYPES_CAMIONS[1][:2] if rng.random() < 0.35 else TYPES_CAMIONS[2][:2]
            charge, contenu, reste = 0.0, [], []
            for num, p in restant:
                if charge + p <= cap or not contenu:
                    charge += min(p, cap)
                    contenu.append(num)
                else:
                    reste.append([num, p])
            restant = reste
            id_exp = f"EXP{n_exp:05d}"
            for num in contenu:
                affectation[num] = id_exp
            expeditions.append({"num_expedition": id_exp, "date_expedition": jour, "region_destination": region,
                                "type_camion": type_c, "capacite_palettes": cap,
                                "palettes_chargees": min(charge, cap), "nb_commandes": len(contenu)})
            n_exp += 1

    exp = pd.DataFrame(expeditions)
    exp["code_transporteur"] = rng.choice(trp_codes, size=len(exp), p=trp_poids)

    # ---- planning des quais : affectation de chaque camion au quai libre le plus tôt
    lignes_temps = []
    for jour, grp in exp.groupby("date_expedition"):
        n = len(grp)
        surcharge = n > 22  # jours de pic : préparation qui prend du retard
        # créneaux de départ répartis entre 9 h et 18 h, avec un peu d'aléa
        departs = np.sort(np.linspace(9 * 60, 18 * 60, n) + rng.normal(0, 20, n))
        quai_libre = {f"Q{i}": 6 * 60 for i in range(1, NB_QUAIS + 1)}
        for (idx, row), dep_plan in zip(grp.iterrows(), departs):
            dep_plan = int(round(dep_plan / 15) * 15)                 # créneau au quart d'heure
            duree_prevue = int(25 + 3.5 * row["palettes_chargees"])  # temps de chargement standard
            arrivee_plan = dep_plan - duree_prevue - 45               # camion attendu avec 45 min de marge
            t = row["code_transporteur"]
            retard_arr = 0
            if rng.random() > fiab[t]:
                retard_arr = int(min(rng.exponential(retard_moy[t]), 300))  # plafonné à 5 h
            arrivee = arrivee_plan + retard_arr + int(rng.integers(-15, 10))
            quai = min(quai_libre, key=quai_libre.get)
            attente_quai = max(0, quai_libre[quai] - arrivee)
            # préparation pas toujours prête : plus fréquent les jours de pic
            retard_prep = int(min(rng.exponential(70), 240)) if rng.random() < (0.28 if surcharge else 0.07) else 0
            debut = max(arrivee, quai_libre[quai], arrivee_plan + retard_prep)
            duree = int(25 + 3.5 * row["palettes_chargees"] + rng.normal(0, 8))
            fin = debut + max(15, duree)
            retard_docs = int(min(rng.exponential(40), 120)) if rng.random() < 0.05 else 0
            depart = max(dep_plan, fin + 10 + retard_docs)
            quai_libre[quai] = depart + 10  # le camion occupe le quai jusqu'à son départ

            retard_dep = depart - dep_plan
            cause = ""
            if retard_dep > 15:
                contributions = {
                    "Arrivée tardive du camion": max(0, arrivee - arrivee_plan),
                    "Préparation non terminée": retard_prep,
                    "Quai indisponible": attente_quai,
                    "Documents / facturation": retard_docs,
                }
                cause = max(contributions, key=contributions.get)
                if contributions[cause] == 0:
                    cause = "Chargement plus long que prévu"
            lignes_temps.append({
                "index": idx, "code_quai": quai,
                "heure_arrivee_prevue": arrivee_plan, "heure_arrivee_camion": arrivee,
                "heure_debut_chargement": debut, "heure_fin_chargement": fin,
                "heure_depart_prevue": dep_plan, "heure_depart_reelle": depart,
                "cause_retard": cause,
            })

    temps = pd.DataFrame(lignes_temps).set_index("index")
    exp = exp.join(temps)

    def horodatage(col):
        return exp["date_expedition"] + pd.to_timedelta(exp[col], unit="min")

    for col in ["heure_arrivee_prevue", "heure_arrivee_camion", "heure_debut_chargement",
                "heure_fin_chargement", "heure_depart_prevue", "heure_depart_reelle"]:
        exp[col] = horodatage(col).dt.strftime("%Y-%m-%d %H:%M")
    exp["date_expedition"] = exp["date_expedition"].dt.date

    # ---- date de livraison réelle de chaque commande
    cmd["num_expedition"] = cmd["num_commande"].map(affectation)
    e = exp.set_index("num_expedition")
    dep_reel = pd.to_datetime(cmd["num_expedition"].map(e["heure_depart_reelle"]))
    dep_prev = pd.to_datetime(cmd["num_expedition"].map(e["heure_depart_prevue"]))
    trp = cmd["num_expedition"].map(e["code_transporteur"])
    retard_h = (dep_reel - dep_prev).dt.total_seconds() / 3600
    transit = cmd["delai_transport_jours"].astype(int).copy()
    # un départ très tardif fait manquer la fenêtre de livraison du client
    seuil = np.where(cmd["delai_transport_jours"] == 0, 1.5, 3)
    transit += (retard_h > seuil).astype(int)
    # incidents sur la route : plus fréquents chez TRP04
    p_incident = np.where(trp == "TRP04", 0.12, 0.03)
    transit += (rng.random(len(cmd)) < p_incident).astype(int)
    date_liv = dep_reel.dt.normalize() + pd.to_timedelta(transit, unit="D")
    date_liv = date_liv.where(date_liv.dt.dayofweek != 6, date_liv + pd.Timedelta(days=1))
    cmd["date_livraison_reelle"] = date_liv.dt.date

    commandes = commandes.merge(cmd[["num_commande", "num_expedition", "date_livraison_reelle"]], on="num_commande")
    colonnes = ["num_expedition", "date_expedition", "region_destination", "code_transporteur", "type_camion",
                "capacite_palettes", "palettes_chargees", "nb_commandes", "code_quai",
                "heure_arrivee_prevue", "heure_arrivee_camion", "heure_debut_chargement", "heure_fin_chargement",
                "heure_depart_prevue", "heure_depart_reelle", "cause_retard"]
    return commandes, exp[colonnes]


# --------------------------------------------------------------------------
# 4. Écriture des fichiers
# --------------------------------------------------------------------------
def main():
    DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)
    produits = creer_produits()
    clients = creer_clients()
    transporteurs = creer_transporteurs()
    quais = creer_quais()
    commandes, lignes = creer_commandes(clients, produits)
    lignes = appliquer_ecarts_de_livraison(lignes, commandes)
    commandes, expeditions = creer_expeditions(commandes, lignes, clients, produits, transporteurs)

    fichiers = {"produits": produits, "clients": clients, "transporteurs": transporteurs, "quais": quais,
                "commandes": commandes, "lignes_commande": lignes, "expeditions": expeditions}
    for nom, df in fichiers.items():
        # utf-8-sig : les accents s'affichent correctement à l'ouverture dans Excel
        df.to_csv(DOSSIER_SORTIE / f"{nom}.csv", index=False, encoding="utf-8-sig")
        print(f"{nom:<16} {len(df):>7} lignes")
    print(f"\nFichiers écrits dans : {DOSSIER_SORTIE}")


if __name__ == "__main__":
    main()