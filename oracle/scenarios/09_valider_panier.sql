-- 09 | Payer un panier : tout passe, ou rien. L'appelant fait COMMIT ; en cas d'erreur, Oracle annule l'effet de la procédure.
CREATE OR REPLACE PROCEDURE pr_valider_panier(p_panier IN NUMBER, p_paiement IN VARCHAR2) IS
  v_achete panier.achete%TYPE;
  v_lignes PLS_INTEGER;
  v_manque VARCHAR2(4000);
  v_total  panier.total%TYPE;
  CURSOR c_jeux IS
    SELECT id FROM jeu WHERE id IN (SELECT id_jeu FROM ligne_panier WHERE id_panier = p_panier) ORDER BY id FOR UPDATE;
BEGIN
  -- 1. le panier est verrouillé : un double clic ne le paie pas deux fois
  BEGIN
    SELECT achete INTO v_achete FROM panier WHERE id = p_panier FOR UPDATE;
  EXCEPTION
    WHEN NO_DATA_FOUND THEN RAISE_APPLICATION_ERROR(-20091, 'Panier inconnu : ' || p_panier);
  END;
  IF v_achete = 'Y' THEN
    RAISE_APPLICATION_ERROR(-20092, 'Panier déjà payé : ' || p_panier);
  END IF;

  -- 2. les jeux sont verrouillés à l'ouverture du curseur, toujours dans le même ordre
  OPEN c_jeux;
  CLOSE c_jeux;

  SELECT COUNT(*), LISTAGG(CASE WHEN j.stock < l.quantite THEN j.nom END, ', ') WITHIN GROUP (ORDER BY j.id)
  INTO v_lignes, v_manque
  FROM ligne_panier l JOIN jeu j ON j.id = l.id_jeu
  WHERE l.id_panier = p_panier;
  IF v_lignes = 0 THEN
    RAISE_APPLICATION_ERROR(-20093, 'Panier vide : ' || p_panier);
  ELSIF v_manque IS NOT NULL THEN
    RAISE_APPLICATION_ERROR(-20094, 'Stock insuffisant : ' || v_manque);
  END IF;

  -- 3. les prix sont figés, puis le panier est payé ; le déclencheur 17 retire les exemplaires du stock
  UPDATE ligne_panier l SET prix_unitaire = (SELECT j.prix FROM jeu j WHERE j.id = l.id_jeu) WHERE l.id_panier = p_panier;
  v_total := fn_total_panier(p_panier);
  UPDATE panier SET achete = 'Y', date_achat = TRUNC(SYSDATE), paiement = p_paiement, total = v_total WHERE id = p_panier;
END;
/
-- Exemple : BEGIN pr_valider_panier(7, 'cb'); COMMIT; END;
