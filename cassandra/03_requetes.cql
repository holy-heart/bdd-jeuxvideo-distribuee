-- Chaque question lit une seule partition : un seul groupe de nœuds répond, quelle que soit la taille du cluster.
CONSISTENCY QUORUM;

-- Les achats du client 2
SELECT date_creation, id_panier, achete, total FROM boutique.paniers_par_client WHERE id_client = 2;

-- Combien a-t-il dépensé depuis le 1er janvier 2024 ?
SELECT SUM(total) FROM boutique.paniers_par_client WHERE id_client = 2 AND date_creation >= '2024-01-01';

-- Le contenu d'un panier
SELECT nom_jeu, quantite, prix_unitaire FROM boutique.lignes_par_panier WHERE id_panier = 1;

-- Le chiffre d'affaires de mars 2025
SELECT COUNT(*) AS ventes, SUM(total) AS chiffre_affaires FROM boutique.ventes_par_mois WHERE mois = '2025-03';

-- Le stock d'un jeu
SELECT nom, stock, genres, consoles FROM boutique.jeux WHERE id = 2;

-- Retirer un exemplaire seulement s'il en reste : transaction légère, les copies se mettent d'accord avant d'écrire
UPDATE boutique.jeux SET stock = 7980 WHERE id = 2 IF stock = 7981;
