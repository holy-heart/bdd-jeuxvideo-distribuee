-- 11 | Afficher, genre par genre, les jeux bien approvisionnés. Un seul curseur trié, au lieu d'une requête
--      relancée pour chaque genre.
CREATE OR REPLACE PROCEDURE pr_catalogue_par_genre(p_stock_minimum INTEGER DEFAULT 500) AS $$
DECLARE
  c_jeux CURSOR FOR
    SELECT g.nom AS genre, j.nom AS jeu
    FROM genre g
    LEFT JOIN jeu_genre jg ON jg.id_genre = g.id
    LEFT JOIN jeu j ON j.id = jg.id_jeu AND j.stock > p_stock_minimum
    ORDER BY g.id, j.nom;
  v_genre TEXT := '';
BEGIN
  FOR l IN c_jeux LOOP
    IF l.genre <> v_genre THEN
      v_genre := l.genre;
      RAISE NOTICE 'Genre : %', v_genre;
    END IF;
    IF l.jeu IS NOT NULL THEN
      RAISE NOTICE '  %', l.jeu;
    END IF;
  END LOOP;
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_catalogue_par_genre(500);
