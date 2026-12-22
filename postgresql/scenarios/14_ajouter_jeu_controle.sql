-- 14 | Ajouter un jeu en signalant une valeur interdite au lieu d'interrompre le traitement (prix ou stock négatif).
CREATE OR REPLACE PROCEDURE pr_ajouter_jeu_controle(p_nom TEXT, p_sortie DATE, p_prix NUMERIC, p_stock INTEGER, p_editeur TEXT, INOUT p_message TEXT DEFAULT NULL) AS $$
BEGIN
  CALL pr_ajouter_jeu(p_nom, p_sortie, p_prix, p_stock, p_editeur);
  p_message := 'Jeu ajouté';
EXCEPTION
  WHEN check_violation THEN
    p_message := 'Refusé : le prix et le stock ne peuvent pas être négatifs';
  WHEN unique_violation THEN
    p_message := 'Refusé : ce jeu existe déjà';
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_ajouter_jeu_controle('Le Phare', '2024-04-11', 59.99, -50, (SELECT nom FROM editeur WHERE id = 1));
