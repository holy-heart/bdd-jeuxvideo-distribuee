-- 01 | Combien un client a-t-il dépensé ?
CREATE OR REPLACE FUNCTION fn_total_achats(p_client IN NUMBER) RETURN NUMBER IS
  v_total NUMBER;
BEGIN
  SELECT NVL(SUM(total), 0) INTO v_total FROM panier WHERE id_client = p_client AND achete = 'Y';
  RETURN v_total;
END;
/
-- Exemple : SELECT fn_total_achats(1) FROM dual;
