from datetime import date
from decimal import Decimal

import psycopg
from psycopg import errors
import pytest


def un(cnx, sql, *p):
    return cnx.execute(sql, p).fetchone()[0]


def nouveau_panier(cnx, *lignes, client=1, promotion=1):
    p = un(cnx, "INSERT INTO panier (id_client, id_promotion) VALUES (%s, %s) RETURNING id", client, promotion)
    for jeu, quantite in lignes:
        cnx.execute("INSERT INTO ligne_panier (id_panier, id_jeu, quantite) VALUES (%s, %s, %s)", (p, jeu, quantite))
    return p


def jeux_en_stock(cnx, n, minimum=50):
    return [l[0] for l in cnx.execute("SELECT id FROM jeu WHERE stock >= %s ORDER BY id LIMIT %s", (minimum, n))]


def test_donnees_chargees_et_coherentes(boutique):
    _, volumes, controles, _ = boutique
    assert volumes["client"] == 1000 and volumes["jeu"] == 100 and volumes["panier"] == 3000
    assert len(controles) == 7 and not any(controles.values())


def test_01_total_achats_client(pg):
    """Le total vient des paniers du client, pas du panier qui porte le même numéro."""
    ecarts = un(pg, """SELECT COUNT(*) FROM client c WHERE fn_total_achats(c.id) <>
                       COALESCE((SELECT SUM(total) FROM panier p WHERE p.id_client = c.id AND p.achete), 0)""")
    assert ecarts == 0 and un(pg, "SELECT fn_total_achats(-1)") == 0


def test_02_la_somme_des_mois_fait_le_total(pg):
    mois = un(pg, "SELECT SUM(fn_ca_mensuel(m::date)) FROM generate_series('2022-01-01'::date, '2025-04-01', '1 month') m")
    assert mois == un(pg, "SELECT SUM(total) FROM panier WHERE achete")


def test_03_top_ventes_ignore_les_paniers_ouverts(pg):
    jeu = jeux_en_stock(pg, 1)[0]
    avant = pg.execute("SELECT * FROM fn_top_ventes(100)").fetchall()
    nouveau_panier(pg, (jeu, 9999))
    assert pg.execute("SELECT * FROM fn_top_ventes(100)").fetchall() == avant
    assert [l[2] for l in avant] == sorted((l[2] for l in avant), reverse=True)


def test_04_nom_complet(pg):
    assert un(pg, "SELECT fn_nom_complet(1)") == " ".join(pg.execute("SELECT prenom, nom FROM client WHERE id = 1").fetchone())
    assert un(pg, "SELECT fn_nom_complet(-1)") == "Client inconnu"


def test_05_telephone(pg):
    bon = un(pg, "SELECT id FROM client WHERE telephone LIKE '+%%' LIMIT 1")
    mauvais = un(pg, "SELECT id FROM client WHERE telephone LIKE '01.%%' LIMIT 1")
    assert un(pg, "SELECT fn_telephone_valide(%s)", bon) is True
    with pytest.raises(errors.CheckViolation, match="Numéro invalide"):
        pg.execute("SELECT fn_telephone_valide(%s)", [mauvais])


def test_06_et_14_ajouter_un_jeu(pg):
    editeur = un(pg, "SELECT nom FROM editeur WHERE id = 1")
    message = lambda *v: pg.execute("CALL pr_ajouter_jeu_controle(%s, '2024-04-11', %s, %s, %s)", v).fetchone()[0]
    assert message("Le Phare", Decimal("59.99"), 10, editeur) == "Jeu ajouté"
    assert message("Le Phare", Decimal("59.99"), 10, editeur).startswith("Refusé : ce jeu existe")
    assert message("Autre", Decimal("59.99"), -50, editeur).startswith("Refusé : le prix et le stock")
    assert un(pg, "SELECT COUNT(*) FROM jeu WHERE nom IN ('Le Phare', 'Autre')") == 1
    with pytest.raises(errors.NoDataFound, match="Éditeur inconnu"):
        pg.execute("CALL pr_ajouter_jeu('X', '2024-01-01', 1, 1, 'personne')")


def test_07_le_stock_ne_devient_jamais_negatif(pg):
    pg.execute("CALL pr_modifier_stock(%s, -10)", jeux_en_stock(pg, 1))
    with pytest.raises(errors.CheckViolation):
        pg.execute("CALL pr_modifier_stock(1, -1000000)")


def test_08_la_promotion_ne_se_cumule_pas(pg):
    a, b = jeux_en_stock(pg, 2)
    p = nouveau_panier(pg, (a, 1), (b, 2))
    plein = un(pg, "SELECT total FROM panier WHERE id = %s", p)
    passe = un(pg, "SELECT COALESCE(SUM(total), 0) FROM panier WHERE id_client = 1 AND achete")
    for _ in range(2):
        pg.execute("CALL pr_appliquer_promotion(1, 3)")
    assert un(pg, "SELECT total FROM panier WHERE id = %s", p) == (plein * Decimal("0.75")).quantize(Decimal("0.01"), "ROUND_HALF_UP")
    assert un(pg, "SELECT SUM(total) FROM panier WHERE id_client = 1 AND achete") == passe


def test_09_et_17_le_stock_baisse_pour_toutes_les_lignes(pg):
    jeux = jeux_en_stock(pg, 3)
    stock = lambda: [un(pg, "SELECT stock FROM jeu WHERE id = %s", j) for j in jeux]
    avant = stock()
    p = nouveau_panier(pg, *zip(jeux, (1, 2, 3)))
    pg.execute("CALL pr_valider_panier(%s, 'cb')", [p])
    assert [a - b for a, b in zip(avant, stock())] == [1, 2, 3]
    achete, jour, paiement = pg.execute("SELECT achete, date_achat, paiement FROM panier WHERE id = %s", [p]).fetchone()
    assert achete and jour == un(pg, "SELECT CURRENT_DATE") and paiement == "cb"
    assert un(pg, "SELECT COUNT(*) FROM ligne_panier WHERE id_panier = %s AND prix_unitaire IS NULL", p) == 0


def test_09_stock_insuffisant_rien_ne_change(pg):
    a, b = jeux_en_stock(pg, 2)
    p = nouveau_panier(pg, (a, 1), (b, 1))
    pg.execute("UPDATE jeu SET stock = 0 WHERE id = %s", [b])
    avant = un(pg, "SELECT stock FROM jeu WHERE id = %s", a)
    with pytest.raises(errors.CheckViolation, match="Stock insuffisant"), pg.transaction():
        pg.execute("CALL pr_valider_panier(%s, 'cb')", [p])
    assert un(pg, "SELECT stock FROM jeu WHERE id = %s", a) == avant and not un(pg, "SELECT achete FROM panier WHERE id = %s", p)


@pytest.mark.parametrize("cas, message", [("double", "déjà payé"), ("vide", "Panier vide"), ("absent", "Panier inconnu")])
def test_09_cas_refuses(pg, cas, message):
    p = -1 if cas == "absent" else nouveau_panier(pg, *([(jeux_en_stock(pg, 1)[0], 1)] if cas == "double" else []))
    if cas == "double":
        pg.execute("CALL pr_valider_panier(%s, 'cb')", [p])
    with pytest.raises(psycopg.Error, match=message):
        pg.execute("CALL pr_valider_panier(%s, 'cb')", [p])


def test_10_et_18_un_nouveau_prix_ne_touche_pas_les_achats_passes(pg):
    achats = un(pg, "SELECT SUM(total) FROM panier WHERE achete")
    ouverts = un(pg, "SELECT SUM(total) FROM panier WHERE NOT achete")
    pg.execute("CALL pr_augmenter_prix(2, 0)")
    assert un(pg, "SELECT SUM(total) FROM panier WHERE achete") == achats
    assert abs(un(pg, "SELECT SUM(total) FROM panier WHERE NOT achete") - 2 * ouverts) <= Decimal("5")        # arrondis au centime
    assert un(pg, "SELECT COUNT(*) FROM panier WHERE total <> fn_total_panier(id)") == 0


@pytest.mark.parametrize("procedure, attendu", [("pr_catalogue_par_genre(500)", "Genre : Action"), ("pr_catalogue_par_region()", "Région : Canada")])
def test_11_et_13_catalogues(pg, procedure, attendu):
    messages = []
    pg.add_notice_handler(lambda m: messages.append(m.message_primary))
    pg.execute(f"CALL {procedure}")
    titres = [m for m in messages if not m.startswith(" ")]
    assert messages[0] == attendu and len(titres) == len(set(titres)) == (12 if "genre" in procedure else 5)


def test_12_paniers_en_attente(pg):
    p = nouveau_panier(pg, (jeux_en_stock(pg, 1)[0], 2), client=7)
    lignes = {l[0]: l[2] for l in pg.execute("SELECT * FROM fn_paniers_en_attente(7)")}
    assert lignes[p] == 2 and len(lignes) == un(pg, "SELECT COUNT(*) FROM panier WHERE id_client = 7 AND NOT achete")


def test_15_un_courriel_un_compte(pg):
    with pytest.raises(errors.UniqueViolation, match="déjà utilisé"), pg.transaction():
        pg.execute("INSERT INTO client (prenom, nom, email) VALUES ('A', 'B', 'CLIENT1@example.org')")
    pg.execute("ALTER TABLE client DISABLE TRIGGER tr_email_unique")
    with pytest.raises(errors.UniqueViolation, match="ux_client_email"):
        pg.execute("INSERT INTO client (prenom, nom, email) VALUES ('A', 'B', 'CLIENT1@example.org')")


def test_16_le_total_suit_les_lignes(pg):
    a, b = jeux_en_stock(pg, 2)
    prix = {j: un(pg, "SELECT prix FROM jeu WHERE id = %s", j) for j in (a, b)}
    p = nouveau_panier(pg, (a, 1), (b, 1))
    total = lambda: un(pg, "SELECT total FROM panier WHERE id = %s", p)
    assert total() == prix[a] + prix[b]
    pg.execute("UPDATE ligne_panier SET quantite = 3 WHERE id_panier = %s AND id_jeu = %s", [p, a])
    assert total() == 3 * prix[a] + prix[b]
    pg.execute("DELETE FROM ligne_panier WHERE id_panier = %s", [p])
    assert total() == 0


def test_19_recommandations_verifiees_a_la_main(pg):
    """Les clients A et B partagent un jeu, B et C un autre : C n'apparaît qu'à la profondeur 2."""
    creer = lambda n: un(pg, "INSERT INTO client (prenom, nom, email) VALUES ('T', 'T', %s) RETURNING id", f"{n}@test.example.org")
    jeu = lambda n: un(pg, "INSERT INTO jeu (nom, prix, stock, id_editeur) VALUES (%s, 1, 100, 1) RETURNING id", f"Test {n}")
    a, b, c = map(creer, "abc")
    j1, j2, j3 = map(jeu, (1, 2, 3))
    for client, jeux in ((a, [j1]), (b, [j1, j2]), (c, [j2, j3])):
        pg.execute("CALL pr_valider_panier(%s, 'cb')", [nouveau_panier(pg, *((j, 1) for j in jeux), client=client)])
    reco = lambda n: [l[0] for l in pg.execute("SELECT * FROM fn_recommandations(%s, %s)", (a, n))]
    assert reco(1) == [j2] and reco(2) == [j2, j3]


def test_19_ne_recommande_jamais_un_jeu_deja_achete(pg):
    reco = {l[0] for l in pg.execute("SELECT * FROM fn_recommandations(2, 2)")}
    achetes = {l[0] for l in pg.execute("SELECT DISTINCT id_jeu FROM ligne_panier l JOIN panier p ON p.id = l.id_panier WHERE p.id_client = 2 AND p.achete")}
    assert reco and not reco & achetes


def test_les_contraintes_refusent_un_achat_incomplet(pg):
    with pytest.raises(errors.CheckViolation, match="ck_achat_complet"):
        pg.execute("INSERT INTO panier (id_client, achete, date_achat) VALUES (1, TRUE, %s)", [date(2025, 1, 1)])


def test_survente_impossible(boutique):
    from mesures.concurrence import ACHETEURS, STOCK, essai
    assert ACHETEURS > STOCK and essai("pr_valider_panier", boutique[0]) == (STOCK, 0)
