-- 08 | Appliquer une promotion aux paniers ouverts d'un client. Une seule instruction au lieu d'un curseur ;
--      relancer la procédure ne cumule pas la remise, et les achats passés ne bougent pas.
CREATE OR REPLACE PROCEDURE pr_appliquer_promotion(p_client INTEGER, p_promotion INTEGER) AS $$
BEGIN
  UPDATE panier SET id_promotion = p_promotion WHERE id_client = p_client AND NOT achete;
  UPDATE panier SET total = fn_total_panier(id) WHERE id_client = p_client AND NOT achete;
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_appliquer_promotion(4, 3);
