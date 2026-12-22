-- 07 | Ajouter ou retirer des exemplaires. La contrainte ck_jeu_stock refuse un stock négatif.
CREATE OR REPLACE PROCEDURE pr_modifier_stock(p_jeu IN NUMBER, p_ecart IN NUMBER) IS
BEGIN
  UPDATE jeu SET stock = stock + p_ecart WHERE id = p_jeu;
  IF SQL%NOTFOUND THEN
    RAISE_APPLICATION_ERROR(-20007, 'Jeu inconnu : ' || p_jeu);
  END IF;
END;
/
-- Exemple : BEGIN pr_modifier_stock(1, -30); END;
