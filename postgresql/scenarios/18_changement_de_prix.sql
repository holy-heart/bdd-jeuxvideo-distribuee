-- 18 | Un nouveau prix se répercute sur les paniers ouverts, jamais sur les achats passés.
CREATE OR REPLACE FUNCTION tf_changement_de_prix() RETURNS TRIGGER AS $$
BEGIN
  -- une fois pour toute l'instruction, même si elle change mille prix
  UPDATE panier SET total = fn_total_panier(panier.id)
  WHERE NOT achete AND id IN (
    SELECT l.id_panier
    FROM apres a
    JOIN avant v ON v.id = a.id AND v.prix <> a.prix
    JOIN ligne_panier l ON l.id_jeu = a.id
  );
  RETURN NULL;
END $$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER tr_changement_de_prix
AFTER UPDATE ON jeu
REFERENCING OLD TABLE AS avant NEW TABLE AS apres
FOR EACH STATEMENT EXECUTE FUNCTION tf_changement_de_prix();
