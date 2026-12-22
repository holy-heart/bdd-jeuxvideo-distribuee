"""Prépare les fichiers « aplatis » que Cassandra charge avec COPY : une table par question, sans jointure.

    python -m outils.preparer_cassandra --taille petit

Écrit donnees/<taille>/cassandra/*.csv, lus par cassandra/02_import.cql.
"""
import argparse
import csv

from .configuration import RACINE, TABLES, lire


def preparer(taille="petit"):
    t = {n: [dict(zip(c, l)) for l in ls] for n in TABLES for c, ls in [lire(taille, n)]}
    nom = lambda table: {l["id"]: l["nom"] for l in t[table]}
    editeurs, consoles, genres, jeux = nom("editeur"), nom("console"), nom("genre"), nom("jeu")

    def ensemble(liaison, cle, noms, jeu):
        return "{" + ", ".join(sorted(f"'{noms[l[cle]]}'" for l in par_jeu[liaison].get(jeu, []))) + "}"
    par_jeu = {}
    for liaison in ("jeu_genre", "jeu_console"):
        par_jeu[liaison] = {}
        for l in t[liaison]:
            par_jeu[liaison].setdefault(l["id_jeu"], []).append(l)
    centimes = lambda v: "" if v is None else f"{v:.2f}"
    booleen = {True: "true", False: "false"}
    return {
        "paniers_par_client": (["id_client", "date_creation", "id_panier", "achete", "date_achat", "paiement", "total"],
                               [[p["id_client"], p["date_creation"], p["id"], booleen[p["achete"]], p["date_achat"], p["paiement"], centimes(p["total"])] for p in t["panier"]]),
        "lignes_par_panier": (["id_panier", "id_jeu", "nom_jeu", "quantite", "prix_unitaire"],
                              [[l["id_panier"], l["id_jeu"], jeux[l["id_jeu"]], l["quantite"], centimes(l["prix_unitaire"])] for l in t["ligne_panier"]]),
        "ventes_par_mois": (["mois", "date_achat", "id_panier", "id_client", "total"],
                            [[f"{p['date_achat']:%Y-%m}", p["date_achat"], p["id"], p["id_client"], centimes(p["total"])] for p in t["panier"] if p["achete"]]),
        "jeux": (["id", "nom", "editeur", "date_sortie", "prix", "stock", "genres", "consoles"],
                 [[j["id"], j["nom"], editeurs[j["id_editeur"]], j["date_sortie"], centimes(j["prix"]), j["stock"],
                   ensemble("jeu_genre", "id_genre", genres, j["id"]), ensemble("jeu_console", "id_console", consoles, j["id"])] for j in t["jeu"]]),
        "clients": (["id", "prenom", "nom", "pays", "email", "telephone", "date_inscription"],
                    [[c[k] for k in ("id", "prenom", "nom", "pays", "email", "telephone", "date_inscription")] for c in t["client"]])}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--taille", default="petit")
    taille = p.parse_args().taille
    dossier = RACINE / "donnees" / taille / "cassandra"
    dossier.mkdir(parents=True, exist_ok=True)
    for table, (colonnes, lignes) in preparer(taille).items():
        with open(dossier / f"{table}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(colonnes)
            w.writerows(lignes)
        print(f"  {table:<20}{len(lignes):>9,}".replace(",", " "))
