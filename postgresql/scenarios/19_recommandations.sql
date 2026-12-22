-- 19 | Quels jeux recommander ? Ceux des clients qui ont acheté les mêmes jeux, de proche en proche, sans dépasser p_profondeur.
--      Chaque client et chaque jeu ne sont visités qu'une fois. Une requête récursive simple les revisite
--      à chaque niveau (voir mesures/methodes_naives.sql).
CREATE OR REPLACE FUNCTION fn_recommandations(p_client INTEGER, p_profondeur INTEGER DEFAULT 1)
RETURNS TABLE (id_jeu INTEGER, nom VARCHAR, clients_proches BIGINT) AS $$
DECLARE
  v_deja_achetes INTEGER[];
  v_jeux         INTEGER[];
  v_jeux_vus     INTEGER[] := '{}';
  v_nouveaux     INTEGER[] := ARRAY[p_client];
  v_clients_vus  INTEGER[] := ARRAY[p_client];
BEGIN
  FOR niveau IN 1 .. p_profondeur LOOP
    -- les jeux de ces clients, moins ceux déjà explorés
    SELECT ARRAY_AGG(DISTINCT l.id_jeu) INTO v_jeux
    FROM panier p JOIN ligne_panier l ON l.id_panier = p.id
    WHERE p.achete AND p.id_client = ANY (v_nouveaux) AND l.id_jeu <> ALL (v_jeux_vus);
    v_deja_achetes := COALESCE(v_deja_achetes, v_jeux, '{}');
    EXIT WHEN v_jeux IS NULL;
    v_jeux_vus := v_jeux_vus || v_jeux;

    -- les acheteurs de ces jeux, moins ceux déjà connus
    SELECT ARRAY_AGG(DISTINCT p.id_client) INTO v_nouveaux
    FROM ligne_panier l JOIN panier p ON p.id = l.id_panier
    WHERE p.achete AND l.id_jeu = ANY (v_jeux) AND p.id_client <> ALL (v_clients_vus);
    EXIT WHEN v_nouveaux IS NULL;
    v_clients_vus := v_clients_vus || v_nouveaux;
  END LOOP;

  RETURN QUERY
  SELECT j.id, j.nom, COUNT(DISTINCT p.id_client)
  FROM panier p
  JOIN ligne_panier l ON l.id_panier = p.id
  JOIN jeu j ON j.id = l.id_jeu
  WHERE p.achete AND p.id_client = ANY (v_clients_vus) AND p.id_client <> p_client AND j.id <> ALL (v_deja_achetes)
  GROUP BY j.id, j.nom
  ORDER BY COUNT(DISTINCT p.id_client) DESC, j.id;
END $$ LANGUAGE plpgsql STABLE
-- Sans ce réglage, PostgreSQL garde au bout de quelques appels un plan « générique », calculé sans connaître la taille
-- des tableaux : 2,3 s au lieu de 0,35 s sur la taille « moyen ».
SET plan_cache_mode = force_custom_plan;

-- Exemple : SELECT * FROM fn_recommandations(2, 1) LIMIT 5;
