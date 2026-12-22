-- 04 | Comment s'appelle ce client ?
CREATE OR REPLACE FUNCTION fn_nom_complet(p_client IN NUMBER) RETURN VARCHAR2 IS
  v_nom VARCHAR2(200 CHAR);
BEGIN
  SELECT prenom || ' ' || nom INTO v_nom FROM client WHERE id = p_client;
  RETURN v_nom;
EXCEPTION
  WHEN NO_DATA_FOUND THEN                        -- Oracle lève une erreur quand SELECT INTO ne trouve rien
    RETURN 'Client inconnu';
END;
/
-- Exemple : SELECT fn_nom_complet(1) FROM dual;
