-- 12 | Quels paniers un client n'a-t-il pas encore payés ?
CREATE OR REPLACE FUNCTION fn_paniers_en_attente(p_client IN NUMBER) RETURN SYS_REFCURSOR IS
  c_paniers SYS_REFCURSOR;
BEGIN
  OPEN c_paniers FOR
    SELECT p.id, p.date_creation, NVL(SUM(l.quantite), 0) AS articles, p.total
    FROM panier p
    LEFT JOIN ligne_panier l ON l.id_panier = p.id
    WHERE p.id_client = p_client AND p.achete = 'N'
    GROUP BY p.id, p.date_creation, p.total
    ORDER BY p.date_creation, p.id;
  RETURN c_paniers;
END;
/
