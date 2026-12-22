-- 13 | Afficher les régions, leurs éditeurs et leurs jeux. Un seul curseur suffit, sans imbrication.
CREATE OR REPLACE PROCEDURE pr_catalogue_par_region() AS $$
DECLARE
  c_jeux CURSOR FOR
    SELECT e.region, e.nom AS editeur, j.nom AS jeu
    FROM editeur e
    LEFT JOIN jeu j ON j.id_editeur = e.id
    ORDER BY e.region, e.nom, j.nom;
  v_region TEXT := '';
  v_editeur TEXT := '';
BEGIN
  FOR l IN c_jeux LOOP
    IF l.region <> v_region THEN
      v_region := l.region;
      v_editeur := '';
      RAISE NOTICE 'Région : %', v_region;
    END IF;
    IF l.editeur <> v_editeur THEN
      v_editeur := l.editeur;
      RAISE NOTICE '  Éditeur : %', v_editeur;
    END IF;
    IF l.jeu IS NOT NULL THEN
      RAISE NOTICE '    %', l.jeu;
    END IF;
  END LOOP;
END $$ LANGUAGE plpgsql;

-- Exemple : CALL pr_catalogue_par_region();
