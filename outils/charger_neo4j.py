"""Construit le graphe dans Neo4j, puis compare ses totaux à ceux des fichiers CSV.

    python -m outils.charger_neo4j --taille petit

Les fichiers de donnees/<taille> doivent être visibles dans le dossier d'import de Neo4j ; docker-compose.yml s'en charge.
"""
import argparse
import re
import time

from neo4j import GraphDatabase

from .configuration import NEO4J, RACINE, lire

DOSSIER = RACINE / "neo4j"


def instructions(nom):
    texte = re.sub(r"^\s*//.*$", "", (DOSSIER / nom).read_text(encoding="utf-8"), flags=re.M)
    return [i.strip() for i in re.split(r";[ \t]*(?:\n|$)", texte) if i.strip()]


def questions(nom):
    """Les requêtes nommées d'un fichier : (nom, question, cypher)."""
    texte = (DOSSIER / nom).read_text(encoding="utf-8")
    return [(m[1], m[2].strip(), m[3].strip()) for m in re.finditer(r"^// @(\w+) \| (.*)\n([\s\S]*?);[ \t]*(?:\n|$)", texte, re.M)]


def ouvrir():
    return GraphDatabase.driver(NEO4J["uri"], auth=(NEO4J["utilisateur"], NEO4J["mot_de_passe"]))


def charger(taille="petit", bavard=True):
    with ouvrir() as pilote, pilote.session() as s:
        s.run("MATCH (n) CALL { WITH n DETACH DELETE n } IN TRANSACTIONS OF 10000 ROWS").consume()
        debut = time.perf_counter()
        for i in instructions("01_contraintes.cypher") + instructions("02_import.cypher"):
            s.run(i).consume()
        duree = time.perf_counter() - debut
        un = lambda q: s.run(q).single()[0]
        table = {t: lire(taille, t)[1] for t in ("client", "jeu", "panier", "ligne_panier", "jeu_genre", "jeu_console")}
        controles = {
            "Clients": (un("MATCH (n:Client) RETURN count(n)"), len(table["client"])),
            "Jeux": (un("MATCH (n:Jeu) RETURN count(n)"), len(table["jeu"])),
            "Paniers reliés à un client": (un("MATCH (:Client)-[:A_REMPLI]->(p:Panier) RETURN count(p)"), len(table["panier"])),
            "Relations CONTIENT": (un("MATCH ()-[r:CONTIENT]->() RETURN count(r)"), len(table["ligne_panier"])),
            "Relations DU_GENRE": (un("MATCH ()-[r:DU_GENRE]->() RETURN count(r)"), len(table["jeu_genre"])),
            "Relations DISPONIBLE_SUR": (un("MATCH ()-[r:DISPONIBLE_SUR]->() RETURN count(r)"), len(table["jeu_console"])),
            "Exemplaires vendus": (un("MATCH (:Panier {achete: true})-[c:CONTIENT]->() RETURN sum(c.quantite)"),
                                   sum(l[3] for l in table["ligne_panier"] if l[4] is not None)),
            "Chiffre d'affaires en centimes": (un("MATCH (p:Panier {achete: true}) RETURN toInteger(round(sum(round(p.total * 100))))"),
                                               sum(round(p[7] * 100) for p in table["panier"] if p[4]))}
    if bavard:
        for nom, (graphe, fichiers) in controles.items():
            print(f"  {'OK   ' if graphe == fichiers else 'ÉCHEC'} {nom:<32}{graphe:>12,}".replace(",", " ") + ("" if graphe == fichiers else f"  attendu {fichiers}"))
        print(f"Graphe construit en {duree:.1f} s")
    return controles, duree


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--taille", default="petit")
    controles, _ = charger(p.parse_args().taille)
    raise SystemExit(any(a != b for a, b in controles.values()))
