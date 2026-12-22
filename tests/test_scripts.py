"""Vérifications de texte, sans base. Elles ne prouvent pas que les scripts Oracle, Neo4j ou Cassandra s'exécutent."""
import csv
import json
import re

from conftest import RACINE

PG, ORA = RACINE / "postgresql", RACINE / "oracle"
lire = lambda *p: RACINE.joinpath(*p).read_text(encoding="utf-8")


def colonnes(dossier):
    texte = re.sub(r"--.*", "", (dossier / "01_schema.sql").read_text(encoding="utf-8"))
    return {t: re.findall(r"^  (\w+)\s+(?:INTEGER|NUMBER|VARCHAR2?|DATE|NUMERIC|BOOLEAN|CHAR)\b", corps, re.M)
            for t, corps in re.findall(r"CREATE TABLE (\w+) \((.*?)\n\);", texte, re.S)}


def objets(dossier):
    return {f.name: set(re.findall(r"CREATE OR REPLACE (?:FUNCTION|PROCEDURE|TRIGGER) ((?:fn|pr|tr)_\w+)", f.read_text(encoding="utf-8")))
            for f in sorted((dossier / "scenarios").glob("*.sql"))}


def test_postgresql_et_oracle_ont_les_memes_tables_et_colonnes():
    assert colonnes(PG) == colonnes(ORA) and len(colonnes(PG)) == 10


def test_chaque_scenario_existe_dans_les_deux_bases():
    assert objets(PG) == objets(ORA) and len(objets(PG)) == 19 and all(objets(PG).values())


def test_les_csv_ont_les_colonnes_du_schema():
    for table, attendues in colonnes(PG).items():
        with open(RACINE / "donnees" / "petit" / f"{table}.csv", encoding="utf-8") as f:
            assert next(csv.reader(f)) == attendues, table


def test_cassandra_les_fichiers_prepares_vont_avec_les_tables():
    from outils.preparer_cassandra import preparer
    schema = re.sub(r"--.*", "", lire("cassandra", "01_schema.cql"))
    tables = {t: set(re.findall(r"^  (\w+)\s+(?:int|text|date|decimal|boolean|set<text>)", c, re.M)) for t, c in re.findall(r"EXISTS boutique\.(\w+) \((.*?)\n\)", schema, re.S)}
    prepares = preparer("petit")
    assert {t: set(c) for t, (c, _) in prepares.items()} == tables
    copies = dict(re.findall(r"COPY boutique\.(\w+) \((.*?)\)", lire("cassandra", "02_import.cql")))
    assert {t: c.split(", ") for t, c in copies.items()} == {t: c for t, (c, _) in prepares.items()}
    stock = next(l[5] for l in prepares["jeux"][1] if l[0] == 2)
    assert f"IF stock = {stock}" in lire("cassandra", "03_requetes.cql")


def test_neo4j_dix_requetes_et_types_connus():
    questions = lambda f: re.findall(r"^// @(\w+) \|", lire("neo4j", f), re.M)
    assert len(questions("03_requetes.cypher")) == 10 and len(questions("04_exploration.cypher")) == 3
    crees = set(re.findall(r"\[(?:\w+)?:(\w+)\]", lire("neo4j", "02_import.cypher")))
    utilises = {x for f in ("03_requetes.cypher", "04_exploration.cypher") for m in re.findall(r"\[(?:\w+)?:([A-Z_|]+)", lire("neo4j", f)) for x in m.split("|")}
    assert len(crees) == 6 and utilises <= crees


def test_aucun_mot_de_passe_dans_le_depot():
    for f in RACINE.rglob("*"):
        if f.is_file() and f.suffix in (".py", ".yml", ".md", ".sql", ".cql", ".cypher"):
            assert not re.search(r"(password|mot_de_passe)\s*[=:]\s*[\"'][^\"'{]{3,}[\"']", f.read_text(encoding="utf-8"), re.I), f


def test_les_resultats_cites_dans_le_readme_sont_ceux_mesures():
    readme, r = lire("README.md"), json.loads(lire("resultats", "optimisations.json"))
    for nom in ("ca_mensuel", "historique_client", "recommandations"):
        rapport = r[nom]["avant"]["mediane_ms"] / r[nom]["apres"]["mediane_ms"]
        assert f"{rapport:.0f} fois" in readme, (nom, rapport)
    ventes = [e["ventes"] for e in json.loads(lire("resultats", "concurrence.json"))["sans_verrou"]]
    assert f"{min(ventes)} à {max(ventes)}" in readme
