-- 16 | Le total d'un panier ouvert suit ses lignes. Déclencheur composé : on note les paniers touchés ligne par ligne,
--      et on recalcule une fois l'instruction finie, quand ligne_panier peut de nouveau être lue.
CREATE OR REPLACE FUNCTION fn_total_panier(p_panier IN NUMBER) RETURN NUMBER IS
  v_total NUMBER;
BEGIN
  SELECT NVL(ROUND(SUM(l.quantite * NVL(l.prix_unitaire, j.prix)) * (1 - MAX(r.taux_remise)), 2), 0) INTO v_total
  FROM ligne_panier l
  JOIN jeu j ON j.id = l.id_jeu
  JOIN panier p ON p.id = l.id_panier
  JOIN promotion r ON r.id = p.id_promotion
  WHERE l.id_panier = p_panier;
  RETURN v_total;
END;
/
CREATE OR REPLACE TRIGGER tr_total_panier
FOR INSERT OR DELETE OR UPDATE OF quantite ON ligne_panier
COMPOUND TRIGGER
  v_paniers t_entiers := t_entiers();

  AFTER EACH ROW IS
  BEGIN
    v_paniers.EXTEND;
    v_paniers(v_paniers.LAST) := NVL(:NEW.id_panier, :OLD.id_panier);
  END AFTER EACH ROW;

  AFTER STATEMENT IS
    v_total panier.total%TYPE;
  BEGIN
    FOR p IN (SELECT DISTINCT column_value AS id FROM TABLE(v_paniers)) LOOP
      v_total := fn_total_panier(p.id);
      UPDATE panier SET total = v_total WHERE id = p.id AND achete = 'N';
    END LOOP;
  END AFTER STATEMENT;
END tr_total_panier;
/
