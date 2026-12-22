-- 05 | Le numéro du client est-il utilisable ? Rend 1, car une fonction appelée en SQL ne rend pas de BOOLEAN avant Oracle 23ai.
CREATE OR REPLACE FUNCTION fn_telephone_valide(p_client IN NUMBER) RETURN NUMBER IS
  v_numero client.telephone%TYPE;
BEGIN
  SELECT MAX(telephone) INTO v_numero FROM client WHERE id = p_client;
  IF v_numero IS NULL OR NOT REGEXP_LIKE(v_numero, '^\+?[0-9]{10,15}$') THEN
    RAISE_APPLICATION_ERROR(-20005, 'Numéro invalide pour le client ' || p_client || ' : ' || NVL(v_numero, 'aucun'));
  END IF;
  RETURN 1;
END;
/
-- Exemple : SELECT fn_telephone_valide(1) FROM dual;
