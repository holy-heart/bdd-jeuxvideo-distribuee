-- 09 | Payer un panier : tout passe, ou rien. C'est la transaction centrale de la boutique.
CREATE OR REPLACE PROCEDURE pr_valider_panier(p_panier INTEGER, p_paiement TEXT) AS $$
DECLARE
  v_achete BOOLEAN;
  v_manque TEXT;
BEGIN
  -- 1. le panier est verrouillé : un double clic ne le paie pas deux fois
  SELECT achete INTO v_achete FROM panier WHERE id = p_panier FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'Panier inconnu : %', p_panier USING ERRCODE = 'no_data_found';
  ELSIF v_achete THEN
    RAISE EXCEPTION 'Panier déjà payé : %', p_panier USING ERRCODE = 'check_violation';
  ELSIF NOT EXISTS (SELECT 1 FROM ligne_panier WHERE id_panier = p_panier) THEN
    RAISE EXCEPTION 'Panier vide : %', p_panier USING ERRCODE = 'check_violation';
  END IF;

  -- 2. les jeux sont verrouillés, toujours dans le même ordre : personne d'autre ne vend le dernier exemplaire,
  --    et deux acheteurs ne peuvent pas s'attendre l'un l'autre
  PERFORM 1 FROM jeu WHERE id IN (SELECT id_jeu FROM ligne_panier WHERE id_panier = p_panier) ORDER BY id FOR UPDATE;

  SELECT STRING_AGG(j.nom, ', ' ORDER BY j.id) INTO v_manque
  FROM ligne_panier l JOIN jeu j ON j.id = l.id_jeu
  WHERE l.id_panier = p_panier AND j.stock < l.quantite;
  IF v_manque IS NOT NULL THEN
    RAISE EXCEPTION 'Stock insuffisant : %', v_manque USING ERRCODE = 'check_violation';
  END IF;

  -- 3. les prix sont figés, puis le panier est payé ; le déclencheur 17 retire les exemplaires du stock
  UPDATE ligne_panier l SET prix_unitaire = j.prix FROM jeu j WHERE j.id = l.id_jeu AND l.id_panier = p_panier;
  UPDATE panier SET achete = TRUE, date_achat = CURRENT_DATE, paiement = p_paiement, total = fn_total_panier(p_panier) WHERE id = p_panier;
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_valider_panier(7, 'cb');
