-- 13 | Afficher les régions, leurs éditeurs et leurs jeux, avec un seul curseur.
CREATE OR REPLACE PROCEDURE pr_catalogue_par_region IS
  CURSOR c_jeux IS
    SELECT e.region, e.nom AS editeur, j.nom AS jeu
    FROM editeur e
    LEFT JOIN jeu j ON j.id_editeur = e.id
    ORDER BY e.region, e.nom, j.nom;
  v_region  editeur.region%TYPE := '-';
  v_editeur editeur.nom%TYPE := '-';
BEGIN
  FOR l IN c_jeux LOOP
    IF l.region <> v_region THEN
      v_region := l.region;
      v_editeur := '-';
      DBMS_OUTPUT.PUT_LINE('Région : ' || v_region);
    END IF;
    IF l.editeur <> v_editeur THEN
      v_editeur := l.editeur;
      DBMS_OUTPUT.PUT_LINE('  Éditeur : ' || v_editeur);
    END IF;
    IF l.jeu IS NOT NULL THEN
      DBMS_OUTPUT.PUT_LINE('    ' || l.jeu);
    END IF;
  END LOOP;
END;
/
