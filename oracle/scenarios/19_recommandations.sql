-- 19 | Quels jeux recommander ? Même exploration que dans PostgreSQL ; les tableaux deviennent des listes t_entiers.
CREATE OR REPLACE FUNCTION fn_recommandations(p_client IN NUMBER, p_profondeur IN NUMBER DEFAULT 1) RETURN SYS_REFCURSOR IS
  v_deja_achetes t_entiers := t_entiers();
  v_jeux         t_entiers;
  v_jeux_vus     t_entiers := t_entiers();
  v_nouveaux     t_entiers := t_entiers(p_client);
  v_clients_vus  t_entiers := t_entiers(p_client);
  c_jeux         SYS_REFCURSOR;
BEGIN
  FOR niveau IN 1 .. p_profondeur LOOP
    SELECT DISTINCT l.id_jeu BULK COLLECT INTO v_jeux
    FROM panier p JOIN ligne_panier l ON l.id_panier = p.id
    WHERE p.achete = 'Y' AND p.id_client IN (SELECT column_value FROM TABLE(v_nouveaux))
      AND l.id_jeu NOT IN (SELECT column_value FROM TABLE(v_jeux_vus));
    IF niveau = 1 THEN
      v_deja_achetes := v_jeux;
    END IF;
    EXIT WHEN v_jeux.COUNT = 0;
    v_jeux_vus := v_jeux_vus MULTISET UNION ALL v_jeux;

    SELECT DISTINCT p.id_client BULK COLLECT INTO v_nouveaux
    FROM ligne_panier l JOIN panier p ON p.id = l.id_panier
    WHERE p.achete = 'Y' AND l.id_jeu IN (SELECT column_value FROM TABLE(v_jeux))
      AND p.id_client NOT IN (SELECT column_value FROM TABLE(v_clients_vus));
    EXIT WHEN v_nouveaux.COUNT = 0;
    v_clients_vus := v_clients_vus MULTISET UNION ALL v_nouveaux;
  END LOOP;

  OPEN c_jeux FOR
    SELECT j.id, j.nom, COUNT(DISTINCT p.id_client) AS clients_proches
    FROM panier p
    JOIN ligne_panier l ON l.id_panier = p.id
    JOIN jeu j ON j.id = l.id_jeu
    WHERE p.achete = 'Y' AND p.id_client <> p_client
      AND p.id_client IN (SELECT column_value FROM TABLE(v_clients_vus))
      AND j.id NOT IN (SELECT column_value FROM TABLE(v_deja_achetes))
    GROUP BY j.id, j.nom
    ORDER BY COUNT(DISTINCT p.id_client) DESC, j.id;
  RETURN c_jeux;
END;
/
-- Exemple : SELECT fn_recommandations(2, 1) FROM dual;
