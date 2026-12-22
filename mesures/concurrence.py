"""Que se passe-t-il quand plusieurs clients paient en même temps les derniers exemplaires ?

    python -m mesures.concurrence

Chaque essai met en vente 20 exemplaires d'un jeu, crée 100 paniers d'un exemplaire et les paie avec 10 connexions simultanées.
Résultat attendu : 20 ventes, 80 refus, stock à zéro. Écrit concurrence.json dans mes_resultats/. Les données créées sont supprimées.
"""
from concurrent.futures import ThreadPoolExecutor
import json

import psycopg

from outils.configuration import POSTGRES, RACINE, RESULTATS

STOCK, ACHETEURS, CONNEXIONS, ESSAIS = 20, 100, 10, 10


def essai(procedure, url=POSTGRES):
    with psycopg.connect(url, autocommit=True) as cnx:
        jeu = cnx.execute("INSERT INTO jeu (nom, prix, stock, id_editeur) VALUES ('Essai de concurrence', 10, %s, 1) RETURNING id", [STOCK]).fetchone()[0]
        paniers = [cnx.execute("INSERT INTO panier (id_client) VALUES (%s) RETURNING id", [i + 1]).fetchone()[0] for i in range(ACHETEURS)]
        with cnx.cursor() as c:
            c.executemany("INSERT INTO ligne_panier (id_panier, id_jeu, quantite) VALUES (%s, %s, 1)", [(p, jeu) for p in paniers])
        contrainte = procedure == "valider_panier_sans_verrou"     # la contrainte stock >= 0 est retirée : elle masquerait le problème
        if contrainte:
            cnx.execute("ALTER TABLE jeu DROP CONSTRAINT IF EXISTS jeu_stock_check; ALTER TABLE panier DISABLE TRIGGER tr_stock_apres_achat")
        try:
            def payer(lot):
                ventes = 0
                with psycopg.connect(url, autocommit=True) as c:
                    for p in lot:
                        try:
                            c.execute(f"CALL {procedure}(%s, 'cb')", [p])
                            ventes += 1
                        except psycopg.errors.RaiseException:
                            pass
                        except psycopg.errors.CheckViolation:
                            pass
                return ventes
            with ThreadPoolExecutor(CONNEXIONS) as pool:
                ventes = sum(pool.map(payer, [paniers[i::CONNEXIONS] for i in range(CONNEXIONS)]))
            return ventes, cnx.execute("SELECT stock FROM jeu WHERE id = %s", [jeu]).fetchone()[0]
        finally:
            cnx.execute("DELETE FROM ligne_panier WHERE id_jeu = %s", [jeu])
            cnx.execute("DELETE FROM panier WHERE id = ANY (%s)", [paniers])
            cnx.execute("DELETE FROM jeu WHERE id = %s", [jeu])
            if contrainte:
                cnx.execute("ALTER TABLE jeu ADD CONSTRAINT jeu_stock_check CHECK (stock >= 0); ALTER TABLE panier ENABLE TRIGGER tr_stock_apres_achat")


def mesurer(url=POSTGRES, essais=ESSAIS):
    return {"stock_mis_en_vente": STOCK, "acheteurs": ACHETEURS, "connexions": CONNEXIONS, "essais": essais,
            **{nom: [dict(zip(("ventes", "stock_final"), essai(p, url))) for _ in range(essais)]
               for nom, p in (("sans_verrou", "valider_panier_sans_verrou"), ("avec_verrous", "pr_valider_panier"))}}


if __name__ == "__main__":
    with psycopg.connect(POSTGRES, autocommit=True) as cnx:
        cnx.execute((RACINE / "mesures" / "methodes_naives.sql").read_text(encoding="utf-8"), prepare=False)
    r = mesurer()
    RESULTATS.mkdir(exist_ok=True)
    (RESULTATS / "concurrence.json").write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for nom in ("sans_verrou", "avec_verrous"):
        print(f"{nom:<13} ventes : {[e['ventes'] for e in r[nom]]}   stock final : {[e['stock_final'] for e in r[nom]]}")
