-- 02 | Quel chiffre d'affaires pour le mois qui contient cette date ?
CREATE OR REPLACE FUNCTION fn_ca_mensuel(p_date DATE) RETURNS NUMERIC AS $$
DECLARE
  v_debut DATE := DATE_TRUNC('month', p_date)::DATE;
  v_fin   DATE := (v_debut + INTERVAL '1 month')::DATE;
  v_total NUMERIC;
BEGIN
  -- la date est comparée telle quelle, sans TO_CHAR : l'index sur date_achat peut servir
  SELECT COALESCE(SUM(total), 0) INTO v_total
  FROM panier
  WHERE achete AND date_achat >= v_debut AND date_achat < v_fin;
  RETURN v_total;
END $$ LANGUAGE plpgsql STABLE;

-- Exemple : SELECT fn_ca_mensuel('2025-03-20');
