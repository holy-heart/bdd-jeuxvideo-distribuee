-- 11 | Afficher, genre par genre, les jeux bien approvisionnés. RAISE NOTICE devient DBMS_OUTPUT (SET SERVEROUTPUT ON).
CREATE OR REPLACE PROCEDURE pr_catalogue_par_genre(p_stock_minimum IN NUMBER DEFAULT 500) IS
  CURSOR c_jeux IS
    SELECT g.nom AS genre, j.nom AS jeu
    FROM genre g
    LEFT JOIN jeu_genre jg ON jg.id_genre = g.id
    LEFT JOIN jeu j ON j.id = jg.id_jeu AND j.stock > p_stock_minimum
    ORDER BY g.id, j.nom;
  v_genre genre.nom%TYPE := '-';                 -- une chaîne vide serait NULL dans Oracle
BEGIN
  FOR l IN c_jeux LOOP
    IF l.genre <> v_genre THEN
      v_genre := l.genre;
      DBMS_OUTPUT.PUT_LINE('Genre : ' || v_genre);
    END IF;
    IF l.jeu IS NOT NULL THEN
      DBMS_OUTPUT.PUT_LINE('  ' || l.jeu);
    END IF;
  END LOOP;
END;
/
