-- 14 | Ajouter un jeu en signalant une valeur interdite. Oracle n'a pas de nom pour ORA-02290 : on lui en donne un.
CREATE OR REPLACE PROCEDURE pr_ajouter_jeu_controle(p_nom IN VARCHAR2, p_sortie IN DATE, p_prix IN NUMBER, p_stock IN NUMBER, p_editeur IN VARCHAR2, p_message OUT VARCHAR2) IS
  e_valeur_interdite EXCEPTION;
  PRAGMA EXCEPTION_INIT(e_valeur_interdite, -2290);
BEGIN
  pr_ajouter_jeu(p_nom, p_sortie, p_prix, p_stock, p_editeur);
  p_message := 'Jeu ajouté';
EXCEPTION
  WHEN e_valeur_interdite THEN
    p_message := 'Refusé : le prix et le stock ne peuvent pas être négatifs';
  WHEN DUP_VAL_ON_INDEX THEN
    p_message := 'Refusé : ce jeu existe déjà';
END;
/
