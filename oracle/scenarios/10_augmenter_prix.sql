-- 10 | Augmenter le prix des jeux sortis depuis plus de N ans. 1.25 = 25 % de plus.
CREATE OR REPLACE PROCEDURE pr_augmenter_prix(p_facteur IN NUMBER, p_age IN NUMBER) IS
BEGIN
  UPDATE jeu SET prix = ROUND(prix * p_facteur, 2) WHERE date_sortie < ADD_MONTHS(TRUNC(SYSDATE), -12 * p_age);
END;
/
-- Exemple : BEGIN pr_augmenter_prix(1.25, 25); END;
