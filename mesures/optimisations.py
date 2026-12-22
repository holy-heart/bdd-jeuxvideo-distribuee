"""Trois optimisations mesurées dans PostgreSQL : l'écriture directe, celle retenue, et le plan d'exécution de chacune.

    python -m mesures.optimisations                      1 et 2, sur la taille « grand »
    python -m mesures.optimisations --recommandations    3, sur la taille « moyen » : l'écriture directe prend plus d'une minute

POSTGRES_URL désigne une base déjà chargée (outils.charger_postgresql). Écrit optimisations.json et
plans/ dans mes_resultats/. Chaque requête est lancée une fois pour rien, puis mesurée.
"""
import json
import statistics
import sys
import time

import psycopg

from outils.configuration import POSTGRES, RACINE, RESULTATS


def mesurer(cnx, requete, fois, avant_chaque=None):
    """Durées en millisecondes, vues du client, après un premier passage qui remplit le cache."""
    durees = []
    for i in range(fois + 1):
        with cnx.transaction(force_rollback=True):
            if avant_chaque:
                avant_chaque(cnx)
            debut = time.perf_counter()
            cnx.execute(requete).fetchall()
            if i:
                durees.append((time.perf_counter() - debut) * 1000)
    durees.sort()
    return {"mesures": fois, "mediane_ms": round(statistics.median(durees), 3), "min_ms": round(durees[0], 3), "max_ms": round(durees[-1], 3),
            "p95_ms": round(durees[int(.95 * (fois - 1))], 3) if fois >= 20 else None}


def plan(cnx, titre, requete):
    return f"{titre}\n\n{requete}\n\n" + "\n".join(l[0] for l in cnx.execute("EXPLAIN (ANALYZE, BUFFERS) " + requete)) + "\n"


def ecrire_plans(nom, *plans):
    (RESULTATS / "plans").mkdir(parents=True, exist_ok=True)
    (RESULTATS / "plans" / f"{nom}.txt").write_text("\n\n".join(plans), encoding="utf-8")


def conditions(un):
    return {"version": un("SHOW server_version"), "shared_buffers": un("SHOW shared_buffers"), "work_mem": un("SHOW work_mem"),
            "paniers": un("SELECT COUNT(*) FROM panier"), "lignes": un("SELECT COUNT(*) FROM ligne_panier")}


def main():
    chemin = RESULTATS / "optimisations.json"
    r = json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}
    with psycopg.connect(POSTGRES, autocommit=True) as cnx:
        cnx.execute((RACINE / "mesures" / "methodes_naives.sql").read_text(encoding="utf-8"), prepare=False)
        un = lambda q: cnx.execute(q).fetchone()[0]
        if "--recommandations" in sys.argv:
            # 3. de proche en proche jusqu'aux clients des clients : l'écriture récursive compte le client lui-même comme premier niveau
            r["recommandations"] = {"conditions": conditions(un), "avant": mesurer(cnx, "SELECT COUNT(*) FROM recommandations_recursives(2, 3)", 3),
                                    "apres": mesurer(cnx, "SELECT COUNT(*) FROM fn_recommandations(2, 2)", 30)}
        else:
            mesurer_lectures(cnx, un, r)
    RESULTATS.mkdir(exist_ok=True)
    chemin.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for nom, m in r.items():
        print(f"{nom:<20} {m['avant']['mediane_ms']:>10.2f} ms  ->  {m['apres']['mediane_ms']:>8.2f} ms   ({m['avant']['mediane_ms'] / m['apres']['mediane_ms']:.0f} fois plus rapide)")


def mesurer_lectures(cnx, un, r):
    # 1. chiffre d'affaires d'un mois : TO_CHAR sur la colonne, contre un intervalle de dates
    assert un("SELECT ca_mensuel_to_char('2024-12-10')") == un("SELECT fn_ca_mensuel('2024-12-10')")
    r["ca_mensuel"] = {"conditions": conditions(un), "avant": mesurer(cnx, "SELECT ca_mensuel_to_char('2024-12-10')", 30), "apres": mesurer(cnx, "SELECT fn_ca_mensuel('2024-12-10')", 30)}
    ecrire_plans("1_ca_mensuel",
                 plan(cnx, "ÉCRITURE DIRECTE", "SELECT SUM(total) FROM panier WHERE TO_CHAR(date_achat, 'MM') = '12' AND TO_CHAR(date_achat, 'YYYY') = '2024' AND achete"),
                 plan(cnx, "ÉCRITURE RETENUE", "SELECT SUM(total) FROM panier WHERE achete AND date_achat >= '2024-12-01' AND date_achat < '2025-01-01'"))

    # 2. historique d'un client : clés étrangères sans index, puis avec
    requete = """SELECT p.id, p.date_achat, j.nom, l.quantite, l.prix_unitaire FROM panier p JOIN ligne_panier l ON l.id_panier = p.id
                 JOIN jeu j ON j.id = l.id_jeu WHERE p.id_client = 2 AND p.achete ORDER BY p.date_achat"""
    with cnx.transaction(force_rollback=True):
        cnx.execute("DROP INDEX ix_panier_client; DROP INDEX ix_ligne_jeu; ALTER TABLE ligne_panier DROP CONSTRAINT ligne_panier_id_panier_id_jeu_key", prepare=False)
        avant = mesurer(cnx, requete, 30)
        sans_index = plan(cnx, "SANS INDEX", requete)
    r["historique_client"] = {"conditions": conditions(un), "avant": avant, "apres": mesurer(cnx, requete, 30)}
    ecrire_plans("2_historique_client", sans_index, plan(cnx, "AVEC INDEX", requete))


if __name__ == "__main__":
    main()
