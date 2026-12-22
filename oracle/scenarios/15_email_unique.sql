-- 15 | Un courriel, un compte. Le corps du déclencheur est dans le déclencheur : Oracle n'a pas de « fonction trigger ».
--      Il ne couvre que l'insertion, car lire client pendant qu'on le modifie est interdit (ORA-04091).
--      La vraie garantie reste l'index unique ux_client_email.
CREATE OR REPLACE TRIGGER tr_email_unique
BEFORE INSERT ON client
FOR EACH ROW
DECLARE
  v_nombre PLS_INTEGER;
BEGIN
  SELECT COUNT(*) INTO v_nombre FROM client WHERE LOWER(email) = LOWER(:NEW.email);
  IF v_nombre > 0 THEN
    RAISE_APPLICATION_ERROR(-20015, 'Courriel déjà utilisé : ' || :NEW.email);
  END IF;
END;
/
