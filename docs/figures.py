"""Schémas et graphiques du README : python docs/figures.py

Les modèles sont dessinés à partir de postgresql/01_schema.sql, l'exemple d'achat vient de donnees/petit et les graphiques
de resultats/. Rien n'est recopié à la main.
"""
import json
from pathlib import Path
import re
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager, pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from outils.configuration import lire  # noqa: E402

for f in (RACINE / "docs" / "polices").glob("*.ttf"):
    font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "IBM Plex Sans", "text.color": "#1D2233"})
ENCRE, TEXTE, TRAIT, FOND = "#1D2233", "#5A6072", "#B9BECB", "#F3F4F8"
REL, CAS, NEO, ALERTE = "#2F5FA8", "#1E7F6B", "#7A4FA3", "#C2410C"      # une couleur par famille de bases, dans toutes les figures


def toile(l, h):
    fig = plt.figure(figsize=(l, h))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, l), ylim=(0, h))
    ax.axis("off")
    return fig, ax


def enregistrer(fig, nom):
    fig.savefig(RACINE / "docs" / "images" / nom, dpi=160, facecolor="white")
    plt.close(fig)


def fleche(ax, a, b, couleur=ENCRE, style="-|>", **k):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=11, linewidth=1.4, color=couleur, **{"shrinkA": 0, "shrinkB": 0, **k}))


# ------------------------------------------------------------------------------------------------ l'achat qui sert d'exemple
def exemple(numero=644):
    t = {n: [dict(zip(c, l)) for l in ls] for n in ("client", "panier", "ligne_panier", "jeu", "promotion") for c, ls in [lire("petit", n)]}
    p = next(p for p in t["panier"] if p["id"] == numero)
    client = next(c for c in t["client"] if c["id"] == p["id_client"])
    lignes = [{**l, "jeu": next(j for j in t["jeu"] if j["id"] == l["id_jeu"])} for l in t["ligne_panier"] if l["id_panier"] == numero]
    return p, client, lignes, next(r for r in t["promotion"] if r["id"] == p["id_promotion"])


def mini_table(ax, x, y, l, titre, entetes, lignes, couleur):
    """(x, y) : coin en haut à gauche."""
    pas = l / len(entetes) if not isinstance(entetes[0], tuple) else None
    ax.add_patch(Rectangle((x, y - .3), l, .3, facecolor=couleur, linewidth=0))
    ax.text(x + .09, y - .16, titre, color="white", weight=600, fontsize=10.5, va="center")
    xs, cx = [], x + .09
    for e in entetes:
        xs.append(cx)
        cx += (e[1] if pas is None else pas)
    noms = [e[0] if pas is None else e for e in entetes]
    for i, valeurs in enumerate([noms, *lignes]):
        yy = y - .3 - .27 * (i + .5)
        for xx, v in zip(xs, valeurs):
            ax.text(xx, yy - .01, v, fontsize=9.5 if i else 8.8, color=ENCRE if i else TEXTE, va="center")
    h = .3 + .27 * (len(lignes) + 1)
    ax.add_patch(Rectangle((x, y - h), l, h, facecolor="none", edgecolor=TRAIT, linewidth=1))
    return h


def noeud(ax, x, y, r, texte, couleur, taille=9.5):
    ax.add_patch(Circle((x, y), r, facecolor=couleur, edgecolor="white", linewidth=1.5, zorder=3))
    ax.text(x, y - .01, texte, color="white", ha="center", va="center", fontsize=taille, zorder=4, linespacing=1.15, weight=600)


def vue_ensemble():
    p, client, lignes, promo = exemple()
    fr = lambda v: f"{v:.2f}".replace(".", ",")
    fig, ax = toile(13.4, 6.7)
    ax.text(.4, 6.3, "Un même achat, rangé de trois façons", fontsize=21, weight=600, va="center")
    ax.text(.4, 5.86, f"{client['prenom']} {client['nom']} achète deux jeux, avec {promo['taux_remise']:.0%} de remise. Total : {fr(p['total'])} €.".replace("%", " %"),
            fontsize=13, color=TEXTE, va="center")
    L = 4.0
    X = (.4, 4.7, 9.0)
    for x, titre, but, detail, couleur in (
            (X[0], "PostgreSQL, puis Oracle", "Encaisser sans se tromper", "Panier, stock et paiement changent\nensemble, ou pas du tout.", REL),
            (X[1], "Cassandra", "Rester ouvert en cas de panne", "Chaque panier existe en trois copies,\nsur quatre machines.", CAS),
            (X[2], "Neo4j", "Comprendre qui achète quoi", "Les liens se suivent directement :\nclients proches, jeux à recommander.", NEO)):
        ax.add_patch(Rectangle((x, 5.33), L, .06, facecolor=couleur, linewidth=0))
        ax.text(x, 5.08, titre, fontsize=14.5, weight=600, va="center", color=couleur)
        ax.text(x, .98, but, fontsize=13, weight=600, va="center")
        ax.text(x, .78, detail, fontsize=11.3, color=TEXTE, va="top", linespacing=1.35)

    # relationnel : les lignes des tables
    x = X[0]
    mini_table(ax, x, 4.78, 1.85, "client", [("id", .5), ("nom", 1)], [[client["id"], client["nom"]]], REL)
    mini_table(ax, x + 2.1, 4.78, 1.9, "panier", [("id", .52), ("id_client", .75), ("total", .5)], [[p["id"], p["id_client"], fr(p["total"])]], REL)
    mini_table(ax, x, 3.68, 4.0, "ligne_panier", [("id_panier", .95), ("id_jeu", .8), ("quantite", .9), ("prix_unitaire", 1)],
               [[p["id"], l["id_jeu"], l["quantite"], fr(l["prix_unitaire"])] for l in lignes], REL)
    mini_table(ax, x, 2.4, 4.0, "jeu", [("id", .95), ("nom", 2.1), ("stock", .6)], [[l["jeu"]["id"], l["jeu"]["nom"], l["jeu"]["stock"]] for l in lignes], REL)

    # Cassandra : quatre machines, trois copies
    x = X[1]
    for i in range(4):
        cx, cy = x + (0, 2.1)[i % 2], 4.72 - (0, 1.62)[i // 2]
        plein = i != 2
        ax.add_patch(Rectangle((cx, cy - 1.4), 1.9, 1.4, facecolor=FOND if plein else "white", edgecolor=CAS if plein else TRAIT, linewidth=1.3))
        ax.text(cx + .12, cy - .2, f"Machine {i + 1}", fontsize=10.8, weight=600, va="center", color=ENCRE if plein else TEXTE)
        if plein:
            ax.add_patch(Rectangle((cx + .12, cy - 1.26), 1.66, .86, facecolor=CAS, linewidth=0))
            ax.text(cx + .22, cy - .83, f"Panier {p['id']}\n{len(lignes)} jeux\n{fr(p['total'])} €", color="white", fontsize=9.6, va="center", linespacing=1.25)
        else:
            ax.text(cx + .12, cy - .83, "d'autres paniers", fontsize=9.8, va="center", color=TEXTE)
    ax.text(x, 1.45, "Placement donné à titre d'exemple", fontsize=9.5, color=TEXTE, va="center")

    # Neo4j : le graphe
    x = X[2]
    c, b = (x + .52, 4.1), (x + 1.95, 3.25)
    cibles = [(x + 3.42, 4.1), (x + 3.42, 2.35)]
    pr = (x + .52, 2.2)
    for a, d, texte, dx, dy in ((c, b, "A_REMPLI", .2, .2), (b, cibles[0], "CONTIENT", -.12, .24), (b, cibles[1], "CONTIENT", .14, .2), (b, pr, "BENEFICIE_DE", .3, -.36)):
        fleche(ax, a, d, TEXTE, shrinkA=37, shrinkB=43, zorder=1)
        ax.text((a[0] + d[0]) / 2 + dx, (a[1] + d[1]) / 2 + dy, texte, fontsize=8.6, color=TEXTE, ha="center", va="center")
    noeud(ax, *c, .5, client["prenom"], NEO, 10.5)
    noeud(ax, *b, .5, f"Panier\n{p['id']}", "#A889C7", 10.5)
    noeud(ax, *pr, .5, f"Remise\n{promo['taux_remise']:.0%}".replace("%", " %"), "#A889C7", 10)
    for (cx, cy), l in zip(cibles, lignes):
        mots = l["jeu"]["nom"].split(" ")
        k = min(range(1, len(mots)), key=lambda k: abs(len(" ".join(mots[:k])) - len(" ".join(mots[k:]))))
        noeud(ax, cx, cy, .56, " ".join(mots[:k]) + "\n" + " ".join(mots[k:]), NEO, 8.8)
    enregistrer(fig, "vue_ensemble.png")


# ------------------------------------------------------------------------------------------------ modèle relationnel, lu dans le DDL
def tables():
    texte = re.sub(r"--.*", "", (RACINE / "postgresql" / "01_schema.sql").read_text(encoding="utf-8"))
    sortie = {}
    for nom, corps in re.findall(r"CREATE TABLE (\w+) \((.*?)\n\);", texte, re.S):
        composee = re.search(r"^  PRIMARY KEY \((.*?)\)", corps, re.M)
        cles = set(composee[1].split(", ")) if composee else set()
        colonnes = []
        for c, reste in re.findall(r"^  (\w+)\s+((?:INTEGER|VARCHAR|DATE|NUMERIC|BOOLEAN).*)$", corps, re.M):
            vise = re.search(r"REFERENCES (\w+)", reste)
            colonnes.append((c, "PRIMARY KEY" in reste or c in cles, vise and vise[1]))
        sortie[nom] = colonnes
    return sortie


def modele_relationnel():
    t, places = tables(), {"client": (.35, 5.9), "promotion": (.35, 2.55), "panier": (3.55, 5.0), "ligne_panier": (6.75, 4.1), "jeu": (9.95, 4.55),
                           "editeur": (9.95, 1.95), "jeu_genre": (6.75, 6.3), "genre": (3.55, 6.3), "jeu_console": (6.75, 1.95), "console": (3.55, 1.5)}
    assert set(t) == set(places)
    fig, ax = toile(13, 6.75)
    l, pas, tete = 2.7, .262, .36
    y = lambda n, i: places[n][1] - tete - pas * (i + .5) - .04
    for n, (x, haut) in places.items():
        h = tete + pas * len(t[n]) + .1
        coeur = n in ("panier", "ligne_panier", "jeu")
        ax.add_patch(Rectangle((x, haut - h), l, h, facecolor="white", edgecolor=REL if coeur else TRAIT, linewidth=1.5 if coeur else 1.1, zorder=2))
        ax.add_patch(Rectangle((x, haut - tete), l, tete, facecolor=REL if coeur else "#E3E7F0", linewidth=0, zorder=3))
        ax.text(x + .12, haut - tete / 2 - .01, n, weight=600, fontsize=12, va="center", color="white" if coeur else ENCRE, zorder=4)
        for i, (c, pk, fk) in enumerate(t[n]):
            ax.text(x + .12, y(n, i), c, fontsize=10.8, va="center", weight=600 if pk else 400, zorder=4)
            ax.text(x + l - .1, y(n, i), "PK, FK" if pk and fk else "PK" if pk else "FK" if fk else "", fontsize=9, va="center", ha="right", color=TEXTE, zorder=4)
    for n, colonnes in t.items():
        for i, (c, _, vise) in enumerate(colonnes):
            if not vise:
                continue
            (xa, _), (xb, _), ya, yb = places[n], places[vise], y(n, i), y(vise, 0)
            if xa == xb:                       # une table au-dessus de l'autre : on contourne par la droite
                pts = [(xa + l, ya), (xa + l + .2, ya), (xa + l + .2, yb), (xb + l, yb)]
            else:
                a, b = (xa + l, xb) if xb > xa else (xa, xb + l)
                m = (a + b) / 2 + (.08 if n in ("jeu_genre", "jeu_console") else 0)
                pts = [(a, ya), (m, ya), (m, yb), (b, yb)]
            ax.plot(*zip(*pts), color="#8F97AB", linewidth=1.3, zorder=1)
    enregistrer(fig, "modele_relationnel.png")


# ------------------------------------------------------------------------------------------------ cluster
def cluster():
    fig, ax = toile(13, 5.7)
    ax.text(.4, 5.3, "Quatre machines virtuelles, trois copies de chaque donnée", fontsize=17, weight=600, va="center")
    l, h, ys = 2.75, 2.55, 2.05
    placement = {"A": (0, 1, 2), "B": (1, 2, 3), "C": (2, 3, 0), "D": (3, 0, 1)}
    for i in range(4):
        x, panne = .4 + i * 3.15, i == 3
        ax.add_patch(Rectangle((x, ys), l, h, facecolor="white" if panne else FOND, edgecolor=ALERTE if panne else CAS, linewidth=1.5, linestyle=(0, (5, 3)) if panne else "-"))
        ax.text(x + .16, ys + h - .27, f"Machine {i + 1}", fontsize=13, weight=600, va="center")
        ax.text(x + .16, ys + h - .58, "en panne" if panne else "point d'entrée du cluster" if i == 0 else "Ubuntu Server", fontsize=11, color=ALERTE if panne else TEXTE, va="center")
        for k, d in enumerate(sorted(d for d, m in placement.items() if i in m)):
            cx = x + .16 + k * .84
            ax.add_patch(Rectangle((cx, ys + .25), .74, 1.2, facecolor="#E7D9D2" if panne else CAS, linewidth=0))
            ax.text(cx + .37, ys + .85, d, color=ALERTE if panne else "white", fontsize=19, weight=600, ha="center", va="center")
        if i and not panne:
            fleche(ax, (x - .4 + .05, ys + h / 2), (x - .05, ys + h / 2), TEXTE, "<|-|>")
    ax.text(.4, 1.45, "Une machine tombe : chaque donnée garde au moins deux copies.", fontsize=13.5, weight=600, va="center")
    ax.text(.4, 1.12, "Au niveau QUORUM, une lecture ou une écriture demande l'accord de deux copies sur trois. La boutique continue.\n"
            "Si deux machines tombent, les données dont il ne reste qu'une copie ne répondent plus à ce niveau.", fontsize=12, color=TEXTE, va="top", linespacing=1.45)
    ax.text(.4, .18, "A, B, C et D sont des groupes de lignes. Schéma de principe : Cassandra répartit en réalité des milliers de petits groupes.", fontsize=10, color=TEXTE, va="center")
    enregistrer(fig, "cluster_cassandra.png")


# ------------------------------------------------------------------------------------------------ deux façons de passer au graphe
def modele_graphe():
    fig, ax = toile(13, 5.5)
    ax.text(.4, 5.1, "Une table, un nœud", fontsize=15, weight=600, va="center")
    ax.text(.4, 4.76, "Trois types de nœuds sur dix ne servent qu'à relier les autres", fontsize=11.5, color=TEXTE, va="center")
    ax.text(6.95, 5.1, "Une table de liaison devient un lien", fontsize=15, weight=600, va="center")
    ax.text(6.95, 4.76, "Le lien CONTIENT porte la quantité et le prix payé", fontsize=11.5, color=TEXTE, va="center")
    ax.plot([6.5, 6.5], [.3, 5.3], color=TRAIT, linewidth=1)

    def graphe(points, liens, r=.44):
        for a, b, nom, dx, dy in liens:
            fleche(ax, points[a][:2], points[b][:2], TEXTE, shrinkA=31, shrinkB=33, zorder=1)
            ax.text((points[a][0] + points[b][0]) / 2 + dx, (points[a][1] + points[b][1]) / 2 + dy, nom, fontsize=8.6, color=TEXTE, ha="center", va="center", zorder=2,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1))
        for nom, (x, y, couleur) in points.items():
            noeud(ax, x, y, r, nom.replace("_", "_\n"), couleur, 9.3)
    P, S = NEO, "#B5583A"
    graphe({"client": (.95, 3.75, P), "panier": (.95, 2.25, P), "promotion": (.95, .8, P), "ligne_panier": (2.45, 2.25, S), "jeu": (3.95, 2.25, P),
            "jeu_genre": (3.95, 3.85, S), "genre": (5.55, 3.85, P), "jeu_console": (3.95, .8, S), "console": (5.55, .8, P), "editeur": (5.55, 2.25, P)},
           [("panier", "client", "id_client", 0, 0), ("panier", "promotion", "id_promotion", 0, 0), ("ligne_panier", "panier", "id_panier", 0, .52), ("ligne_panier", "jeu", "id_jeu", 0, .52),
            ("jeu_genre", "jeu", "id_jeu", 0, 0), ("jeu_genre", "genre", "id_genre", 0, .17), ("jeu_console", "jeu", "id_jeu", 0, 0), ("jeu_console", "console", "id_console", 0, .17), ("jeu", "editeur", "id_editeur", 0, .2)])
    graphe({"Client": (7.5, 3.6, P), "Panier": (8.95, 2.25, P), "Promotion": (7.5, .95, P), "Jeu": (10.75, 2.25, P), "Genre": (12.3, 3.75, P), "Console": (12.3, .8, P), "Editeur": (12.35, 2.25, P)},
           [("Client", "Panier", "A_REMPLI", .12, .1), ("Panier", "Promotion", "BENEFICIE_DE", .2, -.1), ("Panier", "Jeu", "CONTIENT", 0, .2),
            ("Jeu", "Genre", "DU_GENRE", -.1, .1), ("Jeu", "Console", "DISPONIBLE_SUR", -.1, -.1), ("Jeu", "Editeur", "EDITE_PAR", 0, .2)])
    enregistrer(fig, "modele_graphe.png")


# ------------------------------------------------------------------------------------------------ mesures
def survente():
    r = json.loads((RACINE / "resultats" / "concurrence.json").read_text(encoding="utf-8"))
    n, stock = r["essais"], r["stock_mis_en_vente"]
    fig = plt.figure(figsize=(12, 4.2))
    ax = fig.add_axes((.055, .16, .79, .6))
    for i in range(n):
        a, b = r["sans_verrou"][i]["ventes"], r["avec_verrous"][i]["ventes"]
        ax.bar(i - .19, stock, .34, color="#D5D9E4", linewidth=0)
        ax.bar(i - .19, a - stock, .34, bottom=stock, color=ALERTE, linewidth=0)
        ax.text(i - .19, a + .6, a, ha="center", fontsize=11.5, color=ALERTE, weight=600)
        ax.bar(i + .19, b, .34, color=REL, linewidth=0)
        ax.text(i + .19, b + .6, b, ha="center", fontsize=11.5, color=REL, weight=600)
    ax.axhline(stock, color=ENCRE, linewidth=1.2)
    ax.text(n - .42, stock, f"{stock} exemplaires\nen stock", va="center", fontsize=11.5)
    ax.set(xlim=(-.5, n - .5), ylim=(0, 33), xticks=range(n), xticklabels=[f"essai {i + 1}" for i in range(n)], yticks=[])
    ax.tick_params(length=0, labelsize=10.5, labelcolor=TEXTE)
    for c in ("top", "right", "left"):
        ax.spines[c].set_visible(False)
    ax.spines["bottom"].set_color(TRAIT)
    fig.text(.055, .93, f"Combien d'exemplaires vendus quand {r['connexions']} connexions paient en même temps ?", fontsize=16, weight=600, va="center")
    for x, couleur, texte in ((.055, ALERTE, "sans verrou, ventes en trop"), (.32, REL, "avec verrous")):
        fig.patches.append(Rectangle((x, .825), .013, .036, transform=fig.transFigure, facecolor=couleur, linewidth=0))
        fig.text(x + .02, .842, texte, fontsize=12, va="center")
    enregistrer(fig, "survente.png")


def optimisations():
    r = json.loads((RACINE / "resultats" / "optimisations.json").read_text(encoding="utf-8"))
    fig, ax = toile(12, 4.75)
    ax.text(.35, 4.4, "Trois requêtes : écriture directe, puis écriture retenue", fontsize=16, weight=600, va="center")
    duree = lambda ms: (f"{ms / 1000:.1f} s" if ms >= 1000 else f"{ms:.0f} ms" if ms >= 10 else f"{ms:.1f} ms").replace(".", ",")
    for i, (cle, titre, cause) in enumerate((("ca_mensuel", "Chiffre d'affaires d'un mois", "un index sur la date au lieu de lire tous les paniers"),
                                             ("historique_client", "Historique d'un client", "un index sur chaque clé étrangère utile"),
                                             ("recommandations", "Jeux à recommander", "chaque client et chaque jeu visités une seule fois"))):
        a, b = r[cle]["avant"]["mediane_ms"], r[cle]["apres"]["mediane_ms"]
        y = 3.55 - i * 1.28
        ax.text(.35, y + .28, titre, fontsize=13.5, weight=600, va="center")
        ax.text(3.6, y + .28, cause, fontsize=11.5, color=TEXTE, va="center")
        for k, (v, couleur) in enumerate(((a, "#C5CAD8"), (b, REL))):
            yy = y - .13 - k * .33
            ax.add_patch(Rectangle((.35, yy), max(8.6 * v / a, .035), .26, facecolor=couleur, linewidth=0))
            ax.text(.35 + 8.6 * v / a + .12, yy + .12, duree(v), fontsize=11.8, va="center", weight=600 if k else 400, color=REL if k else ENCRE)
        ax.text(11.65, y - .16, f"{a / b:.0f} fois\nplus rapide", fontsize=13, weight=600, ha="right", va="center", color=REL, linespacing=1.15)
    enregistrer(fig, "optimisations.png")


if __name__ == "__main__":
    (RACINE / "docs" / "images").mkdir(parents=True, exist_ok=True)
    for f in (vue_ensemble, modele_relationnel, cluster, modele_graphe, survente, optimisations):
        f()
    print("Figures écrites dans docs/images")
