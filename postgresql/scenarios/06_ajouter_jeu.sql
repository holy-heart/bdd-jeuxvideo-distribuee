-- 06 | Ajouter un jeu au catalogue. L'identifiant vient d'une séquence, plus de MAX(id) + 1 :
--      deux ajouts simultanés ne peuvent plus recevoir le même numéro.
CREATE OR REPLACE PROCEDURE pr_ajouter_jeu(p_nom TEXT, p_sortie DATE, p_prix NUMERIC, p_stock INTEGER, p_editeur TEXT) AS $$
DECLARE
  v_editeur INTEGER;
BEGIN
  SELECT id INTO v_editeur FROM editeur WHERE nom = p_editeur;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'Éditeur inconnu : %', p_editeur USING ERRCODE = 'no_data_found';
  END IF;
  INSERT INTO jeu (nom, date_sortie, prix, stock, id_editeur) VALUES (p_nom, p_sortie, p_prix, p_stock, v_editeur);
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_ajouter_jeu('Le Phare', '2024-04-11', 59.99, 2000, (SELECT nom FROM editeur WHERE id = 1));
