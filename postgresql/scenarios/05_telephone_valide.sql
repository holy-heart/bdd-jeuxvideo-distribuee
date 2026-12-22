-- 05 | Le numéro du client est-il utilisable ? Sinon, une erreur explicite.
CREATE OR REPLACE FUNCTION fn_telephone_valide(p_client INTEGER) RETURNS BOOLEAN AS $$
DECLARE
  v_numero client.telephone%TYPE;
BEGIN
  SELECT telephone INTO v_numero FROM client WHERE id = p_client;
  IF v_numero IS NULL OR v_numero !~ '^\+?[0-9]{10,15}$' THEN
    RAISE EXCEPTION 'Numéro invalide pour le client % : %', p_client, COALESCE(v_numero, 'aucun') USING ERRCODE = 'check_violation';
  END IF;
  RETURN TRUE;
END $$ LANGUAGE plpgsql STABLE;

-- Exemple : SELECT fn_telephone_valide(1);
