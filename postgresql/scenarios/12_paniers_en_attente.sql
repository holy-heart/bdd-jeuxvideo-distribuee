-- 12 | Quels paniers un client n'a-t-il pas encore payés ?
CREATE OR REPLACE FUNCTION fn_paniers_en_attente(p_client INTEGER)
RETURNS TABLE (id_panier INTEGER, date_creation DATE, articles BIGINT, total NUMERIC) AS $$
  SELECT p.id, p.date_creation, COALESCE(SUM(l.quantite), 0), p.total
  FROM panier p
  LEFT JOIN ligne_panier l ON l.id_panier = p.id
  WHERE p.id_client = p_client AND NOT p.achete
  GROUP BY p.id
  ORDER BY p.date_creation, p.id;
$$ LANGUAGE sql STABLE;

-- Exemple : SELECT * FROM fn_paniers_en_attente(6);
