// Dix questions du quotidien de la boutique. Une ligne « // @nom | question » précède chacune.

// @top_ventes | Quels sont les cinq jeux les plus vendus ?
MATCH (p:Panier {achete: true})-[c:CONTIENT]->(j:Jeu)
RETURN j.id AS id, j.nom AS jeu, sum(c.quantite) AS exemplaires
ORDER BY exemplaires DESC, id
LIMIT 5;

// @telephones_invalides | Combien de clients ont un numéro inutilisable ?
MATCH (c:Client)
WHERE NOT c.telephone =~ '^\\+?[0-9]{10,15}$'
RETURN count(c) AS clients;

// @total_client | Combien le client 2 a-t-il dépensé ?
MATCH (:Client {id: 2})-[:A_REMPLI]->(p:Panier {achete: true})
RETURN round(sum(p.total), 2) AS total;

// @liste_clients | Les dix premiers clients par ordre alphabétique
MATCH (c:Client)
RETURN c.nom + ' ' + c.prenom AS client
ORDER BY client
LIMIT 10;

// @retirer_du_stock | Retirer 20 exemplaires d'un jeu, si le stock le permet
MATCH (j:Jeu {id: 4})
WHERE j.stock >= 20
SET j.stock = j.stock - 20
RETURN j.nom AS jeu, j.stock AS stock;

// @ajouter_un_jeu | Ajouter un jeu et le relier à son éditeur et à son genre
MATCH (e:Editeur {id: 2}), (g:Genre {nom: 'Course'})
MERGE (j:Jeu {id: 1000001})
ON CREATE SET j.nom = 'Virage 4', j.prix = 30.20, j.stock = 1000, j.date_sortie = date('2024-05-10')
MERGE (j)-[:EDITE_PAR]->(e)
MERGE (j)-[:DU_GENRE]->(g)
RETURN j.nom AS jeu, e.nom AS editeur;

// @augmenter_les_prix | Augmenter de 20 % les jeux de moins de cinq ans
MATCH (j:Jeu)
WHERE j.date_sortie > date() - duration({years: 5})
SET j.prix = round(j.prix * 1.2, 2)
RETURN count(j) AS jeux_modifies;

// @valider_un_achat | Payer le plus ancien panier en attente et retirer tous ses jeux du stock, dans la même transaction
MATCH (p:Panier {achete: false})
WITH p ORDER BY p.id LIMIT 1
MATCH (p)-[c:CONTIENT]->(j:Jeu)
WITH p, collect({jeu: j, quantite: c.quantite, lien: c}) AS lignes
WHERE all(l IN lignes WHERE l.jeu.stock >= l.quantite)
SET p.achete = true, p.date_achat = date(), p.paiement = 'cb'
FOREACH (l IN lignes | SET (l.jeu).stock = (l.jeu).stock - l.quantite, (l.lien).prix_unitaire = (l.jeu).prix)
RETURN p.id AS panier, size(lignes) AS jeux, p.total AS total;

// @appliquer_une_promotion | Changer la promotion d'un panier en attente et recalculer son total
MATCH (p:Panier {achete: false})-[ancienne:BENEFICIE_DE]->(:Promotion)
WITH p, ancienne ORDER BY p.id DESC LIMIT 1
MATCH (r:Promotion {nom: 'Soldes'})
DELETE ancienne
MERGE (p)-[:BENEFICIE_DE]->(r)
WITH p, r
MATCH (p)-[c:CONTIENT]->(j:Jeu)
WITH p, r, sum(c.quantite * j.prix) AS brut
SET p.total = round(brut * (1 - r.taux_remise), 2)
RETURN p.id AS panier, round(brut, 2) AS avant, p.total AS apres;

// @ca_mensuel | Quel chiffre d'affaires en avril 2025 ?
MATCH (p:Panier)
WHERE p.achete AND p.date_achat >= date('2025-04-01') AND p.date_achat < date('2025-05-01')
RETURN round(sum(p.total), 2) AS chiffre_affaires;
