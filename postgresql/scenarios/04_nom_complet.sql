-- 04 | Comment s'appelle ce client ?
CREATE OR REPLACE FUNCTION fn_nom_complet(p_client INTEGER) RETURNS TEXT AS $$
DECLARE
  v_nom TEXT;
BEGIN
  SELECT prenom || ' ' || nom INTO v_nom FROM client WHERE id = p_client;
  RETURN COALESCE(v_nom, 'Client inconnu');       -- PostgreSQL ne lève pas d'erreur quand SELECT INTO ne trouve rien
END $$ LANGUAGE plpgsql STABLE;

-- Exemple : SELECT fn_nom_complet(1);
