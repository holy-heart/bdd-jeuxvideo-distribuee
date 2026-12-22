-- 17 | Quand un panier est payé, le stock baisse pour toutes ses lignes. MERGE remplace UPDATE ... FROM.
CREATE OR REPLACE TRIGGER tr_stock_apres_achat
AFTER UPDATE OF achete ON panier
FOR EACH ROW
WHEN (NEW.achete = 'Y' AND OLD.achete = 'N')
BEGIN
  MERGE INTO jeu j
  USING (SELECT id_jeu, quantite FROM ligne_panier WHERE id_panier = :NEW.id) l
  ON (j.id = l.id_jeu)
  WHEN MATCHED THEN UPDATE SET j.stock = j.stock - l.quantite;
END;
/
