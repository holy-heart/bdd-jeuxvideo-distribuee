-- L'écriture la plus directe de trois traitements, pour la comparer à celle de postgresql/scenarios/ sur les mêmes données.

-- Chiffre d'affaires d'un mois : TO_CHAR sur la colonne empêche d'utiliser un index sur la date.
CREATE OR REPLACE FUNCTION ca_mensuel_to_char(p_jour DATE) RETURNS NUMERIC AS $$
DECLARE
  v_mois    VARCHAR := TO_CHAR(p_jour, 'MM');
  v_annee   VARCHAR := TO_CHAR(p_jour, 'YYYY');
  v_total   NUMERIC := 0;
BEGIN
  SELECT SUM(total) INTO v_total FROM panier
  WHERE v_mois = TO_CHAR(date_achat, 'MM') AND v_annee = TO_CHAR(date_achat, 'YYYY') AND achete = TRUE;
  RETURN v_total;
END $$ LANGUAGE plpgsql;

-- Paiement sans verrou : le stock est lu, puis modifié. Un autre client peut acheter entre les deux.
CREATE OR REPLACE PROCEDURE valider_panier_sans_verrou(p_panier INTEGER, p_paiement TEXT) AS $$
DECLARE
  l RECORD;
BEGIN
  FOR l IN SELECT lp.quantite, j.stock FROM ligne_panier lp JOIN jeu j ON j.id = lp.id_jeu WHERE lp.id_panier = p_panier LOOP
    IF l.stock < l.quantite THEN
      RAISE EXCEPTION 'Stock insuffisant pour le panier %', p_panier;
    END IF;
  END LOOP;
  UPDATE panier SET achete = TRUE, date_achat = CURRENT_DATE, paiement = p_paiement WHERE id = p_panier;
  UPDATE jeu j SET stock = j.stock - lp.quantite FROM ligne_panier lp WHERE lp.id_panier = p_panier AND lp.id_jeu = j.id;
END $$ LANGUAGE plpgsql;

-- Recommandations en une seule requête récursive : les mêmes clients sont revisités à chaque niveau.
CREATE OR REPLACE FUNCTION recommandations_recursives(p_client INTEGER, p_profondeur INTEGER) RETURNS TABLE (id_jeu INTEGER, nom_jeu VARCHAR) AS $$
BEGIN
  RETURN QUERY
  WITH RECURSIVE proches (id_client, niveau) AS (
    SELECT DISTINCT pa.id_client, 1
    FROM panier pa INNER JOIN ligne_panier ch ON ch.id_panier = pa.id
    WHERE pa.id_client = p_client
    UNION
    SELECT DISTINCT p2.id_client, re.niveau + 1
    FROM proches re
    INNER JOIN panier pa ON re.id_client = pa.id_client
    INNER JOIN ligne_panier ch ON pa.id = ch.id_panier
    INNER JOIN ligne_panier c2 ON c2.id_jeu = ch.id_jeu
    INNER JOIN panier p2 ON p2.id = c2.id_panier
    WHERE c2.id_panier != ch.id_panier AND re.niveau < p_profondeur
  )
  SELECT DISTINCT j.id, j.nom
  FROM proches re
  INNER JOIN panier pa ON pa.id_client = re.id_client
  INNER JOIN ligne_panier ch ON ch.id_panier = pa.id
  INNER JOIN jeu j ON j.id = ch.id_jeu
  WHERE j.id NOT IN (
    SELECT c2.id_jeu FROM panier p2 INNER JOIN ligne_panier c2 ON p2.id = c2.id_panier WHERE p2.id_client = p_client
  );
END $$ LANGUAGE plpgsql;
