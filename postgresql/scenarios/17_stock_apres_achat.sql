-- 17 | Quand un panier est payé, le stock baisse pour toutes ses lignes. UPDATE ... FROM traite tous les jeux du
--      panier d'un coup ; SELECT INTO n'aurait lu que le premier.
CREATE OR REPLACE FUNCTION tf_stock_apres_achat() RETURNS TRIGGER AS $$
BEGIN
  UPDATE jeu j SET stock = j.stock - l.quantite
  FROM ligne_panier l
  WHERE l.id_panier = NEW.id AND j.id = l.id_jeu;
  RETURN NULL;
END $$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER tr_stock_apres_achat
AFTER UPDATE OF achete ON panier
FOR EACH ROW WHEN (NEW.achete AND NOT OLD.achete)
EXECUTE FUNCTION tf_stock_apres_achat();
