-- 07 | Ajouter ou retirer des exemplaires. La contrainte stock >= 0 refuse un stock négatif.
CREATE OR REPLACE PROCEDURE pr_modifier_stock(p_jeu INTEGER, p_ecart INTEGER) AS $$
BEGIN
  UPDATE jeu SET stock = stock + p_ecart WHERE id = p_jeu;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'Jeu inconnu : %', p_jeu USING ERRCODE = 'no_data_found';
  END IF;
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_modifier_stock(1, -30);
