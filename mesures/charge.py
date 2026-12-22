"""La boutique sous charge : plusieurs connexions achètent et consultent en même temps, dans PostgreSQL ou dans Oracle.

    python -m mesures.charge --base postgresql --connexions 1 4 8 --duree 20
    python -m mesures.charge --base oracle --connexions 1 4 8 --duree 20

Le mélange s'inspire de TPC-C, sans suivre son protocole : ce n'est pas un résultat TPC-C.

    45 %  commande      ouvrir un panier et y mettre 1 à 5 jeux       (New-Order)
    43 %  paiement      valider ce panier, stock compris              (Payment)
     8 %  suivi         les paniers en attente d'un client            (Order-Status)
     4 %  statistiques  le chiffre d'affaires d'un mois               (sans équivalent)

Mêmes données, même graine, mêmes tirages pour les deux bases. Ajoute ses résultats à mes_resultats/charge.json.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
import random
import statistics
import time

from outils.configuration import ORACLE, POSTGRES, RESULTATS

SORTIE = RESULTATS / "charge.json"


class PostgreSQL:
    def __init__(self):
        import psycopg
        self.erreur, self.cnx = psycopg.Error, psycopg.connect(POSTGRES)

    def lire(self, sql, *p):
        return self.cnx.execute(sql, p).fetchall()

    def ouvrir(self, client, jeux):
        panier = self.lire("INSERT INTO panier (id_client) VALUES (%s) RETURNING id", client)[0][0]
        with self.cnx.cursor() as c:
            c.executemany("INSERT INTO ligne_panier (id_panier, id_jeu, quantite) VALUES (%s, %s, %s)", [(panier, j, q) for j, q in jeux])
        return panier

    def payer(self, panier):
        self.cnx.execute("CALL pr_valider_panier(%s, 'cb')", (panier,))

    def suivi(self, client):
        self.lire("SELECT * FROM fn_paniers_en_attente(%s)", client)

    def chiffre_affaires(self, jour):
        self.lire("SELECT fn_ca_mensuel(%s)", jour)

    def version(self):
        return "PostgreSQL " + self.lire("SHOW server_version")[0][0]


class Oracle:
    def __init__(self):
        import oracledb
        self.erreur, self.cnx = oracledb.Error, oracledb.connect(**ORACLE)
        self.c = self.cnx.cursor()

    def lire(self, sql, *p):
        return self.c.execute(sql, p).fetchall()

    def ouvrir(self, client, jeux):
        panier = self.c.var(int)
        self.c.execute("INSERT INTO panier (id_client) VALUES (:1) RETURNING id INTO :2", (client, panier))
        panier = panier.getvalue()[0]
        self.c.executemany("INSERT INTO ligne_panier (id_panier, id_jeu, quantite) VALUES (:1, :2, :3)", [(panier, j, q) for j, q in jeux])
        return panier

    def payer(self, panier):
        self.c.callproc("pr_valider_panier", [panier, "cb"])

    def suivi(self, client):
        self.c.execute("SELECT fn_paniers_en_attente(:1) FROM dual", (client,)).fetchone()[0].fetchall()

    def chiffre_affaires(self, jour):
        self.lire("SELECT fn_ca_mensuel(:1) FROM dual", jour)

    def version(self):
        return "Oracle " + self.cnx.version


BASES = {"postgresql": PostgreSQL, "oracle": Oracle}


def session(nom, graine, fin, n_clients, n_jeux):
    """Une connexion qui travaille jusqu'à l'heure de fin. Rend {opération: durées en ms} et le nombre de refus."""
    b, r = BASES[nom](), random.Random(graine)
    durees, refus, ouverts = {"commande": [], "paiement": [], "suivi": [], "statistiques": []}, 0, []
    try:
        while time.perf_counter() < fin:
            tirage = r.random()
            client = r.randint(1, n_clients)
            jeux = sorted({(r.randint(1, n_jeux), r.choice([1, 1, 2])) for _ in range(r.randint(1, 5))})
            jeux = list({j: q for j, q in jeux}.items())
            jour = date(r.randint(2022, 2024), r.randint(1, 12), 1)
            debut = time.perf_counter()
            try:
                if tirage < .45 or (tirage < .88 and not ouverts):
                    op = "commande"
                    ouverts.append(b.ouvrir(client, jeux))
                elif tirage < .88:
                    op = "paiement"
                    b.payer(ouverts.pop())
                elif tirage < .96:
                    op = "suivi"
                    b.suivi(client)
                else:
                    op = "statistiques"
                    b.chiffre_affaires(jour)
                b.cnx.commit()
            except b.erreur as e:
                if "Stock insuffisant" not in str(e):
                    raise
                b.cnx.rollback()
                refus += 1
            durees[op].append((time.perf_counter() - debut) * 1000)
    finally:
        b.cnx.close()
    return durees, refus


def resumer(valeurs):
    v = sorted(valeurs)
    return {"operations": len(v), "mediane_ms": round(statistics.median(v), 2), "p95_ms": round(v[int(.95 * (len(v) - 1))], 2), "max_ms": round(v[-1], 2)} if v else None


def mesurer(nom, connexions, duree):
    b = BASES[nom]()
    n_clients, n_jeux, paniers = (b.lire(f"SELECT COUNT(*) FROM {t}")[0][0] for t in ("client", "jeu", "panier"))
    version = b.version()
    b.cnx.close()
    essais = []
    for n in connexions:
        for chauffe in (True, False):                        # un premier passage court remplit le cache et n'est pas compté
            secondes = min(5, duree) if chauffe else duree
            debut = time.perf_counter()
            with ThreadPoolExecutor(n) as pool:
                resultats = list(pool.map(lambda i: session(nom, 1000 * n + i + chauffe * 500, debut + secondes, n_clients, n_jeux), range(n)))
            reel = time.perf_counter() - debut
        toutes = {op: [d for r, _ in resultats for d in r[op]] for op in resultats[0][0]}
        total = sum(map(len, toutes.values()))
        essais.append({"connexions": n, "duree_s": round(reel, 1), "operations_par_s": round(total / reel, 1), "refus_stock": sum(x for _, x in resultats),
                       "detail": {op: resumer(v) for op, v in toutes.items()}})
        print(f"  {n:>2} connexion(s) : {total / reel:>8.0f} opérations/s   paiement : médiane {essais[-1]['detail']['paiement']['mediane_ms']} ms, p95 {essais[-1]['detail']['paiement']['p95_ms']} ms")
    return {"version": version, "paniers_au_depart": paniers, "clients": n_clients, "jeux": n_jeux, "essais": essais}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base", choices=BASES, default="postgresql")
    p.add_argument("--connexions", type=int, nargs="+", default=[1, 4, 8])
    p.add_argument("--duree", type=int, default=20, help="secondes par essai")
    a = p.parse_args()
    print(a.base)
    resultat = mesurer(a.base, a.connexions, a.duree)
    tous = json.loads(SORTIE.read_text(encoding="utf-8")) if SORTIE.exists() else {}
    tous[a.base] = resultat
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(json.dumps(tous, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
