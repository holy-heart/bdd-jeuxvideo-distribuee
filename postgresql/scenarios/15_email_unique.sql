-- 15 | Un courriel, un compte. Le déclencheur donne un message clair ; la vraie garantie est l'index unique
--      ux_client_email, seul à résister à deux inscriptions simultanées.
CREATE OR REPLACE FUNCTION tf_email_unique() RETURNS TRIGGER AS $$
BEGIN
  IF EXISTS (SELECT 1 FROM client WHERE LOWER(email) = LOWER(NEW.email) AND id <> NEW.id) THEN
    RAISE EXCEPTION 'Courriel déjà utilisé : %', NEW.email USING ERRCODE = 'unique_violation';
  END IF;
  RETURN NEW;
END $$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER tr_email_unique
BEFORE INSERT OR UPDATE OF email ON client
FOR EACH ROW EXECUTE FUNCTION tf_email_unique();
