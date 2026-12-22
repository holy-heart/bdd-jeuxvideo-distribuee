"""Crée la base PostgreSQL et charge les données.

    python -m outils.charger_postgresql --taille petit

La base indiquée par POSTGRES_URL doit exister. Son schéma « public » est vidé.
"""
import argparse
import time

import psycopg

from .configuration import POSTGRES, RACINE, TABLES

DOSSIER = RACINE / "postgresql"


def executer_fichier(cnx, chemin):
    cnx.execute(chemin.read_text(encoding="utf-8"), prepare=False)


def charger(url=POSTGRES, taille="petit", index=True, bavard=True):
    """Tables, données par COPY, puis index et déclencheurs : dans cet ordre, le chargement est bien plus rapide."""
    durees = {}
    with psycopg.connect(url) as cnx:
        cnx.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
        executer_fichier(cnx, DOSSIER / "01_schema.sql")
        debut = time.perf_counter()
        for table in TABLES:
            chemin = RACINE / "donnees" / taille / f"{table}.csv"
            if not chemin.exists():
                raise SystemExit(f"Données absentes. Lancez d'abord : python donnees/generer.py --taille {taille}")
            with chemin.open("rb") as f, cnx.cursor().copy(f"COPY {table} FROM STDIN (FORMAT csv, HEADER MATCH)") as copie:
                while bloc := f.read(1 << 20):
                    copie.write(bloc)
        durees["copie"] = time.perf_counter() - debut
        for table in ("client", "editeur", "jeu", "panier", "ligne_panier"):        # la séquence reprend après le dernier identifiant
            cnx.execute(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), (SELECT MAX(id) FROM {table}))")
        if index:
            debut = time.perf_counter()
            executer_fichier(cnx, DOSSIER / "02_index.sql")
            durees["index"] = time.perf_counter() - debut
        for script in sorted((DOSSIER / "scenarios").glob("*.sql")):
            executer_fichier(cnx, script)
    with psycopg.connect(url, autocommit=True) as cnx:
        cnx.execute("VACUUM ANALYZE")
        volumes = {t: cnx.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}
        controles = dict(cnx.execute((DOSSIER / "03_controles.sql").read_text(encoding="utf-8")).fetchall())
    if bavard:
        for t, n in volumes.items():
            print(f"  {t:<14}{n:>10,}".replace(",", " "))
        for c, n in controles.items():
            print(f"  {'OK   ' if n == 0 else 'ÉCHEC'} {c}" + (f" ({n})" if n else ""))
        print(f"{sum(volumes.values()):,} lignes copiées en {durees['copie']:.1f} s".replace(",", " "))
    return volumes, controles, durees


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--taille", default="petit")
    _, controles, _ = charger(taille=p.parse_args().taille)
    raise SystemExit(1 if any(controles.values()) else 0)
