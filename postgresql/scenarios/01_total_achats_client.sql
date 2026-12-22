-- 01 | Combien un client a-t-il dépensé ?
CREATE OR REPLACE FUNCTION fn_total_achats(p_client INTEGER) RETURNS NUMERIC AS $$
  SELECT COALESCE(SUM(total), 0) FROM panier WHERE id_client = p_client AND achete;
$$ LANGUAGE sql STABLE;

-- Exemple : SELECT fn_total_achats(1);
