-- 18 | Un nouveau prix se répercute sur les paniers ouverts, jamais sur les achats passés.
CREATE OR REPLACE TRIGGER tr_changement_de_prix
FOR UPDATE OF prix ON jeu
COMPOUND TRIGGER
  v_jeux t_entiers := t_entiers();

  AFTER EACH ROW IS
  BEGIN
    IF :NEW.prix <> :OLD.prix THEN
      v_jeux.EXTEND;
      v_jeux(v_jeux.LAST) := :NEW.id;
    END IF;
  END AFTER EACH ROW;

  AFTER STATEMENT IS
  BEGIN
    IF v_jeux.COUNT > 0 THEN
      MERGE INTO panier p
      USING (
        SELECT l.id_panier, ROUND(SUM(l.quantite * j.prix) * (1 - MAX(r.taux_remise)), 2) AS total
        FROM panier o
        JOIN ligne_panier l ON l.id_panier = o.id
        JOIN jeu j ON j.id = l.id_jeu
        JOIN promotion r ON r.id = o.id_promotion
        WHERE o.achete = 'N'
          AND o.id IN (SELECT t.id_panier FROM ligne_panier t WHERE t.id_jeu IN (SELECT column_value FROM TABLE(v_jeux)))
        GROUP BY l.id_panier
      ) t ON (p.id = t.id_panier)
      WHEN MATCHED THEN UPDATE SET p.total = t.total;
    END IF;
  END AFTER STATEMENT;
END tr_changement_de_prix;
/
