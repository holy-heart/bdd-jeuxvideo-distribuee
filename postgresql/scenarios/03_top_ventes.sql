-- 03 | Quels jeux se vendent le mieux ? Seuls les paniers achetés comptent.
CREATE OR REPLACE FUNCTION fn_top_ventes(p_limite INTEGER DEFAULT 5)
RETURNS TABLE (id_jeu INTEGER, nom VARCHAR, exemplaires BIGINT) AS $$
  SELECT j.id, j.nom, v.exemplaires
  FROM (
    SELECT l.id_jeu, SUM(l.quantite) AS exemplaires
    FROM ligne_panier l
    JOIN panier p ON p.id = l.id_panier
    WHERE p.achete
    GROUP BY l.id_jeu
  ) v
  JOIN jeu j ON j.id = v.id_jeu
  ORDER BY v.exemplaires DESC, j.id
  LIMIT p_limite;
$$ LANGUAGE sql STABLE;

-- Exemple : SELECT * FROM fn_top_ventes(5);
