-- 08 | Appliquer une promotion aux paniers ouverts d'un client, sans curseur et sans cumuler les remises.
--      Une instruction UPDATE ne peut pas appeler une fonction qui lit la table modifiée (ORA-04091) : MERGE lit d'abord, écrit ensuite.
CREATE OR REPLACE PROCEDURE pr_appliquer_promotion(p_client IN NUMBER, p_promotion IN NUMBER) IS
BEGIN
  MERGE INTO panier p
  USING (
    SELECT l.id_panier, ROUND(SUM(l.quantite * j.prix) * (1 - MAX(r.taux_remise)), 2) AS total
    FROM panier o
    JOIN ligne_panier l ON l.id_panier = o.id
    JOIN jeu j ON j.id = l.id_jeu
    CROSS JOIN promotion r
    WHERE o.id_client = p_client AND o.achete = 'N' AND r.id = p_promotion
    GROUP BY l.id_panier
  ) t ON (p.id = t.id_panier)
  WHEN MATCHED THEN UPDATE SET p.id_promotion = p_promotion, p.total = t.total;
END;
/
-- Exemple : BEGIN pr_appliquer_promotion(4, 3); END;
