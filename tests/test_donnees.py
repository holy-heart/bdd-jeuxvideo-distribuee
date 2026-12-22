from generer import COLONNES, TAILLES, generer


def test_meme_graine_memes_donnees():
    assert generer("petit", 1) == generer("petit", 1) != generer("petit", 2)


def test_volumes_annonces():
    t = generer("petit")
    clients, jeux, editeurs, paniers = TAILLES["petit"]
    assert (len(t["client"]), len(t["jeu"]), len(t["editeur"]), len(t["panier"])) == (clients, jeux, editeurs, paniers)
    assert list(t) == list(COLONNES)


def test_aucune_donnee_personnelle_plausible():
    t = generer("petit")
    assert all(c[5].endswith("@example.org") for c in t["client"])
    assert all(c[6].startswith(("+33199", "01.99")) for c in t["client"])
    assert not {"mdp", "mot_de_passe"} & set(COLONNES["client"])
