"""
Charge les CSV de data/ dans une base SQLite, puis calcule les KPI.

    1. exécute sql/01_creation_tables.sql (création des tables)
    2. charge les 7 fichiers CSV
    3. exécute chaque requête de sql/02_kpi.sql et affiche le résultat

Usage :
    python src/charger_sqlite.py
"""

from pathlib import Path
import re
import sqlite3

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DATA = RACINE / "data"
DOSSIER_SQL = RACINE / "sql"
BASE = RACINE / "outbound.db"

# ordre de chargement : les dimensions avant les faits (clés étrangères)
TABLES = ["clients", "produits", "transporteurs", "quais", "expeditions", "commandes", "lignes_commande"]


def main():
    con = sqlite3.connect(BASE)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((DOSSIER_SQL / "01_creation_tables.sql").read_text(encoding="utf-8"))

    for table in TABLES:
        df = pd.read_csv(DOSSIER_DATA / f"{table}.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
        df.to_sql(table, con, if_exists="append", index=False)
        print(f"Chargé : {table:<16} {len(df):>7} lignes")
    con.commit()

    texte = (DOSSIER_SQL / "02_kpi.sql").read_text(encoding="utf-8")
    blocs = re.split(r"^-- @kpi: (.+)$", texte, flags=re.MULTILINE)
    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 20)
    for titre, requete in zip(blocs[1::2], blocs[2::2]):
        print(f"\n=== {titre.strip()} ===")
        print(pd.read_sql_query(requete, con).to_string(index=False))

    con.close()
    print(f"\nBase SQLite : {BASE}")


if __name__ == "__main__":
    main()