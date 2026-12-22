-- 10 | Augmenter le prix des jeux sortis depuis plus de N ans. 1.25 = 25 % de plus.
CREATE OR REPLACE PROCEDURE pr_augmenter_prix(p_facteur NUMERIC, p_age INTEGER) AS $$
BEGIN
  UPDATE jeu SET prix = ROUND(prix * p_facteur, 2) WHERE date_sortie < CURRENT_DATE - MAKE_INTERVAL(years => p_age);
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_augmenter_prix(1.25, 25);
