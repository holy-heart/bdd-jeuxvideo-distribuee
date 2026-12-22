-- 02 | Quel chiffre d'affaires pour le mois qui contient cette date ?
CREATE OR REPLACE FUNCTION fn_ca_mensuel(p_date IN DATE) RETURN NUMBER IS
  v_debut DATE := TRUNC(p_date, 'MM');
  v_fin   DATE := ADD_MONTHS(TRUNC(p_date, 'MM'), 1);
  v_total NUMBER;
BEGIN
  SELECT NVL(SUM(total), 0) INTO v_total
  FROM panier
  WHERE achete = 'Y' AND date_achat >= v_debut AND date_achat < v_fin;
  RETURN v_total;
END;
/
-- Exemple : SELECT fn_ca_mensuel(DATE '2025-03-20') FROM dual;
