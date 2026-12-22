-- 16 | Le total d'un panier ouvert suit ses lignes : ajout, quantité modifiée, retrait. La remise est comprise.
CREATE OR REPLACE FUNCTION fn_total_panier(p_panier INTEGER) RETURNS NUMERIC AS $$
  SELECT COALESCE(ROUND(SUM(l.quantite * COALESCE(l.prix_unitaire, j.prix)) * (1 - MAX(r.taux_remise)), 2), 0)
  FROM ligne_panier l
  JOIN jeu j ON j.id = l.id_jeu
  JOIN panier p ON p.id = l.id_panier
  JOIN promotion r ON r.id = p.id_promotion
  WHERE l.id_panier = p_panier;
$$ LANGUAGE sql STABLE;

CREATE OR REPLACE FUNCTION tf_total_panier() RETURNS TRIGGER AS $$
BEGIN
  UPDATE panier SET total = fn_total_panier(id) WHERE id = COALESCE(NEW.id_panier, OLD.id_panier) AND NOT achete;
  RETURN NULL;
END $$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER tr_total_panier
AFTER INSERT OR DELETE OR UPDATE OF quantite ON ligne_panier
FOR EACH ROW EXECUTE FUNCTION tf_total_panier();
