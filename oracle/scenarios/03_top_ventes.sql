-- 03 | Quels jeux se vendent le mieux ? RETURNS TABLE n'existe pas : la fonction rend un curseur.
CREATE OR REPLACE FUNCTION fn_top_ventes(p_limite IN NUMBER DEFAULT 5) RETURN SYS_REFCURSOR IS
  c_ventes SYS_REFCURSOR;
BEGIN
  OPEN c_ventes FOR
    SELECT j.id, j.nom, v.exemplaires
    FROM (
      SELECT l.id_jeu, SUM(l.quantite) AS exemplaires
      FROM ligne_panier l
      JOIN panier p ON p.id = l.id_panier
      WHERE p.achete = 'Y'
      GROUP BY l.id_jeu
    ) v
    JOIN jeu j ON j.id = v.id_jeu
    ORDER BY v.exemplaires DESC, j.id
    FETCH FIRST p_limite ROWS ONLY;
  RETURN c_ventes;
END;
/
-- Exemple : SELECT fn_top_ventes(5) FROM dual;
