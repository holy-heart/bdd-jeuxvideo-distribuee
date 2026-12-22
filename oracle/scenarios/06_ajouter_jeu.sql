-- 06 | Ajouter un jeu au catalogue. L'identifiant vient de la colonne IDENTITY, plus de MAX(id) + 1.
CREATE OR REPLACE PROCEDURE pr_ajouter_jeu(p_nom IN VARCHAR2, p_sortie IN DATE, p_prix IN NUMBER, p_stock IN NUMBER, p_editeur IN VARCHAR2) IS
  v_editeur editeur.id%TYPE;
BEGIN
  SELECT id INTO v_editeur FROM editeur WHERE nom = p_editeur;
  INSERT INTO jeu (nom, date_sortie, prix, stock, id_editeur) VALUES (p_nom, p_sortie, p_prix, p_stock, v_editeur);
EXCEPTION
  WHEN NO_DATA_FOUND THEN
    RAISE_APPLICATION_ERROR(-20006, 'Éditeur inconnu : ' || p_editeur);
END;
/
