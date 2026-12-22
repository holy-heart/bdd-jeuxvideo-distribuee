"""Données fictives de la boutique, reproductibles : même taille et même graine, mêmes fichiers.

    python donnees/generer.py                    taille « petit » dans donnees/petit
    python donnees/generer.py --taille moyen     dans donnees/moyen, ignoré par Git

La taille « petit » est fournie avec le projet. Les tailles « moyen » et « grand » servent aux mesures.
"""
import argparse
import csv
from datetime import date, timedelta
from itertools import accumulate
from pathlib import Path
import random
import time

from faker import Faker

ICI = Path(__file__).resolve().parent
TAILLES = {  # clients, jeux, éditeurs, paniers
    "petit": (1_000, 100, 20, 3_000),
    "moyen": (10_000, 1_000, 60, 100_000),
    "grand": (50_000, 2_000, 100, 500_000),
}
CONSOLES = ["Xbox One", "PC", "PlayStation 1", "PlayStation 2", "PlayStation 3", "PlayStation 4", "Xbox 360"]
GENRES = ["Action", "Aventure", "RPG", "Stratégie", "Simulation", "Sport", "Course", "FPS", "Puzzle", "Horreur", "Plateforme", "MMO"]
REGIONS = ["USA", "UK", "France", "Canada", "China"]
PROMOTIONS = [("Aucune", 0), ("Bienvenue", 0.10), ("Soldes", 0.25), ("Fin de série", 0.50), ("Déstockage", 0.75)]
SUJETS = ["Les Ombres", "La Forge", "Le Royaume", "Les Gardiens", "La Traversée", "Le Dernier Rempart", "Les Marées", "La Course", "Le Phare", "Les Héritiers",
          "La Cité", "Le Labyrinthe", "Les Archives", "La Ligue", "Le Serment", "Les Pilotes", "La Tour", "Le Convoi", "Les Moissons", "La Station"]
SUITES = ["du Nord", "de Verre", "des Brumes", "d'Hiver", "du Désert", "de Minuit", "des Étoiles", "de Corail", "du Volcan", "des Cendres",
          "de Papier", "du Canyon", "des Abysses", "de Fer", "du Couchant", "des Lucioles", "de Sel", "du Lagon", "des Neiges", "de Basalte"]
PAIEMENTS = ["cb", "paypal", "applepay", "googlepay"]
AUJOURDHUI = date(2025, 4, 30)                 # date fixe : les données ne changent pas d'un jour à l'autre
OUVERTURE = date(2022, 1, 1)
COLONNES = {
    "client": ["id", "prenom", "nom", "date_naissance", "pays", "email", "telephone", "date_inscription"],
    "editeur": ["id", "nom", "date_creation", "region"],
    "console": ["id", "nom"],
    "genre": ["id", "nom"],
    "promotion": ["id", "nom", "taux_remise"],
    "jeu": ["id", "nom", "date_sortie", "prix", "stock", "id_editeur"],
    "jeu_console": ["id_jeu", "id_console"],
    "jeu_genre": ["id_jeu", "id_genre"],
    "panier": ["id", "id_client", "id_promotion", "date_creation", "achete", "date_achat", "paiement", "total"],
    "ligne_panier": ["id", "id_panier", "id_jeu", "quantite", "prix_unitaire"],
}


def generer(taille="petit", graine=2025):
    """Rend {table: liste de lignes}, dans l'ordre où les tables peuvent être chargées."""
    n_clients, n_jeux, n_editeurs, n_paniers = TAILLES[taille]
    r = random.Random(graine)
    fake = Faker("fr_FR")
    fake.seed_instance(graine)
    prenoms, noms = [fake.first_name() for _ in range(400)], [fake.last_name() for _ in range(800)]
    pays = [fake.country() for _ in range(60)]
    jour = lambda debut, fin: debut + timedelta(days=r.randint(0, (fin - debut).days))
    t = {"editeur": [[i, fake.unique.company(), jour(date(1975, 1, 1), date(2015, 12, 31)), r.choice(REGIONS)] for i in range(1, n_editeurs + 1)],
         "console": [[i, n] for i, n in enumerate(CONSOLES, 1)], "genre": [[i, n] for i, n in enumerate(GENRES, 1)],
         "promotion": [[i, n, x] for i, (n, x) in enumerate(PROMOTIONS, 1)]}

    t["client"] = []
    for i in range(1, n_clients + 1):
        prenom, nom = r.choice(prenoms), r.choice(noms)
        # une adresse par client ; un numéro sur dix a été saisi avec des séparateurs
        telephone = f"+33199{r.randint(0, 9999999):07d}"
        if r.random() < .1:
            telephone = f"01.99.{telephone[6:8]}.{telephone[8:10]}.{telephone[10:12]}"
        t["client"].append([i, prenom, nom, jour(date(1945, 1, 1), date(2011, 12, 31)), r.choice(pays), f"client{i}@example.org", telephone,
                            jour(date(2015, 1, 1), date(2021, 12, 31))])

    t["jeu"], ancien_prix, episodes = [], {}, {}
    for i in range(1, n_jeux + 1):
        titre = f"{r.choice(SUJETS)} {r.choice(SUITES)}"
        episodes[titre] = episodes.get(titre, 0) + 1
        nom = titre if episodes[titre] == 1 else f"{titre} {episodes[titre]}"
        prix = round(r.choice([9.99, 14.99, 19.99, 29.99, 39.99, 49.99, 59.99, 69.99, 79.99]), 2)
        if r.random() < .3:                    # prix modifié une fois : les achats plus anciens gardent l'ancien prix
            ancien_prix[i] = (jour(date(2023, 1, 1), date(2024, 12, 31)), round(prix * r.choice([.8, 1.25]), 2))
        t["jeu"].append([i, nom, jour(date(1995, 1, 1), date(2021, 12, 31)), prix, None, r.randint(1, n_editeurs)])
    t["jeu_console"] = [[j[0], c] for j in t["jeu"] for c in sorted(r.sample(range(1, len(CONSOLES) + 1), r.choice([1, 1, 2, 3])))]
    t["jeu_genre"] = [[j[0], g] for j in t["jeu"] for g in sorted(r.sample(range(1, len(GENRES) + 1), r.choice([1, 1, 2])))]

    # peu de jeux font beaucoup de ventes, peu de clients font beaucoup d'achats
    poids_jeux = [1 / (k + 5) ** .8 for k in range(n_jeux)]
    r.shuffle(poids_jeux)
    cumul_jeux = list(accumulate(poids_jeux))
    poids_clients = [min(r.paretovariate(1.6), 15) for _ in range(n_clients)]
    acheteurs = r.choices(range(1, n_clients + 1), poids_clients, k=n_paniers)
    jours = [OUVERTURE + timedelta(days=d) for d in range((AUJOURDHUI - OUVERTURE).days + 1)]
    dates = sorted(r.choices(jours, [2.2 if d.month in (11, 12) else 1 for d in jours], k=n_paniers))
    prix_actuel = {j[0]: j[3] for j in t["jeu"]}
    vendu, t["panier"], t["ligne_panier"], id_ligne = dict.fromkeys(prix_actuel, 0), [], [], 0
    for i, (client, creation) in enumerate(zip(acheteurs, dates), 1):
        achete = r.random() < .85
        date_achat = min(creation + timedelta(days=r.choice([0, 0, 0, 1, 3])), AUJOURDHUI) if achete else None
        promo = r.choices(range(1, 6), [70, 12, 10, 6, 2])[0]
        jeux = {r.choices(range(1, n_jeux + 1), cum_weights=cumul_jeux)[0] for _ in range(r.choice([1, 1, 2, 2, 3, 4, 5]))}
        brut = 0
        for jeu in sorted(jeux):
            quantite, prix, id_ligne = r.choice([1, 1, 1, 1, 2, 3]), None, id_ligne + 1
            if achete:                         # le prix est figé au moment de l'achat ; un panier ouvert suit le prix courant
                changement, ancien = ancien_prix.get(jeu, (date.min, None))
                prix = ancien if date_achat < changement else prix_actuel[jeu]
                vendu[jeu] += quantite
            brut += quantite * (prix or prix_actuel[jeu])
            t["ligne_panier"].append([id_ligne, i, jeu, quantite, prix])
        # demi-centime arrondi vers le haut, comme ROUND dans PostgreSQL et Oracle
        centimes = round(brut * 100) * (100 - round(PROMOTIONS[promo - 1][1] * 100))
        t["panier"].append([i, client, promo, creation, achete, date_achat, r.choices(PAIEMENTS, [60, 25, 10, 5])[0] if achete else None,
                            f"{(centimes + 50) // 100 / 100:.2f}"])
    for j in t["jeu"]:
        j[4] = 0 if r.random() < .03 else r.randint(20, 8_000)      # stock restant après l'historique
    return {nom: t[nom] for nom in COLONNES}


def ecrire(tables, dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    for nom, lignes in tables.items():
        with open(dossier / f"{nom}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(COLONNES[nom])
            w.writerows(["" if v is None else {True: "true", False: "false"}[v] if isinstance(v, bool) else v for v in l] for l in lignes)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--taille", choices=TAILLES, default="petit")
    p.add_argument("--graine", type=int, default=2025)
    a = p.parse_args()
    debut = time.perf_counter()
    tables = generer(a.taille, a.graine)
    ecrire(tables, ICI / a.taille)
    for nom, lignes in tables.items():
        print(f"  {nom:<14}{len(lignes):>10,}".replace(",", " "))
    print(f"{sum(map(len, tables.values())):,} lignes écrites dans donnees/{a.taille} en {time.perf_counter() - debut:.1f} s".replace(",", " "))


if __name__ == "__main__":
    main()
