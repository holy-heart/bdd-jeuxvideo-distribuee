-- Contrôles d'intégrité après chargement. Chaque ligne compte des violations : zéro partout est attendu.
SELECT 'Total des paniers conforme aux lignes et à la remise' AS controle, COUNT(*) AS violations
FROM panier WHERE total <> fn_total_panier(id)
UNION ALL
SELECT 'Prix figé sur les lignes achetées, vide sinon', COUNT(*)
FROM ligne_panier l JOIN panier p ON p.id = l.id_panier WHERE (p.achete = 'Y' AND l.prix_unitaire IS NULL) OR (p.achete = 'N' AND l.prix_unitaire IS NOT NULL)
UNION ALL
SELECT 'Date d''achat jamais avant la création du panier', COUNT(*) FROM panier WHERE date_achat < date_creation
UNION ALL
SELECT 'Aucun panier sans ligne', COUNT(*) FROM panier p WHERE NOT EXISTS (SELECT 1 FROM ligne_panier l WHERE l.id_panier = p.id)
UNION ALL
SELECT 'Aucun achat avant la sortie du jeu', COUNT(*)
FROM ligne_panier l JOIN panier p ON p.id = l.id_panier JOIN jeu j ON j.id = l.id_jeu WHERE p.date_achat < j.date_sortie
UNION ALL
SELECT 'Aucun achat avant l''inscription du client', COUNT(*)
FROM panier p JOIN client c ON c.id = p.id_client WHERE p.date_creation < c.date_inscription
UNION ALL
SELECT 'Chaque jeu a au moins un genre et une console', COUNT(*)
FROM jeu j WHERE NOT EXISTS (SELECT 1 FROM jeu_genre g WHERE g.id_jeu = j.id) OR NOT EXISTS (SELECT 1 FROM jeu_console c WHERE c.id_jeu = j.id);
