"""Réglages lus dans l'environnement ou dans un fichier .env à la racine (voir env.example)."""
import csv
from datetime import date
import os
from pathlib import Path
import re

RACINE = Path(__file__).resolve().parent.parent
if (RACINE / ".env").exists():
    for ligne in (RACINE / ".env").read_text(encoding="utf-8").splitlines():
        if m := re.match(r"\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$", ligne):
            os.environ.setdefault(m[1], m[2])

# `resultats/` contient les mesures publiées ; celles que vous refaites vont ailleurs et ne les remplacent pas
RESULTATS = RACINE / os.environ.get("RESULTATS", "mes_resultats")
POSTGRES = os.environ.get("POSTGRES_URL", "postgresql://postgres@localhost:5432/boutique")
ORACLE = {"user": os.environ.get("ORACLE_UTILISATEUR", "boutique"), "password": os.environ.get("ORACLE_MOT_DE_PASSE", ""),
          "dsn": os.environ.get("ORACLE_DSN", "localhost:1521/FREEPDB1")}
NEO4J = {"uri": os.environ.get("NEO4J_URI", "bolt://localhost:7687"), "utilisateur": os.environ.get("NEO4J_UTILISATEUR", "neo4j"),
         "mot_de_passe": os.environ.get("NEO4J_MOT_DE_PASSE", "")}
CASSANDRA = os.environ.get("CASSANDRA_NOEUDS", "127.0.0.1").split(",")
TABLES = ["client", "editeur", "console", "genre", "promotion", "jeu", "jeu_console", "jeu_genre", "panier", "ligne_panier"]
ENTIERS = {"id", "stock", "quantite"}


def lire(taille, table):
    """(colonnes, lignes typées) d'un fichier CSV."""
    chemin = RACINE / "donnees" / taille / f"{table}.csv"
    if not chemin.exists():
        raise SystemExit(f"Données absentes. Lancez d'abord : python donnees/generer.py --taille {taille}")

    def typer(colonne, v):
        if v == "":
            return None
        if colonne in ENTIERS or colonne.startswith("id_"):
            return int(v)
        if colonne.startswith("date_"):
            return date.fromisoformat(v)
        if colonne in ("prix", "prix_unitaire", "total", "taux_remise"):
            return float(v)
        return v == "true" if colonne == "achete" else v
    with open(chemin, encoding="utf-8", newline="") as f:
        lecteur = csv.reader(f)
        colonnes = next(lecteur)
        return colonnes, [tuple(map(typer, colonnes, l)) for l in lecteur]
