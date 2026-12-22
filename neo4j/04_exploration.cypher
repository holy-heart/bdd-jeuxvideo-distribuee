// Ce que le graphe rend simple : suivre des chemins.

// @recommandations | Que recommander au client 2 ? Les jeux des clients qui ont acheté les mêmes jeux que lui.
MATCH (moi:Client {id: 2})-[:A_REMPLI]->(:Panier {achete: true})-[:CONTIENT]->(commun:Jeu)
WITH moi, collect(DISTINCT commun) AS mes_jeux
UNWIND mes_jeux AS commun
MATCH (commun)<-[:CONTIENT]-(:Panier {achete: true})<-[:A_REMPLI]-(proche:Client)
WHERE proche <> moi
WITH mes_jeux, collect(DISTINCT proche) AS proches
UNWIND proches AS proche
MATCH (proche)-[:A_REMPLI]->(:Panier {achete: true})-[:CONTIENT]->(j:Jeu)
WHERE NOT j IN mes_jeux
RETURN j.id AS id, j.nom AS jeu, count(DISTINCT proche) AS clients_proches
ORDER BY clients_proches DESC, id
LIMIT 5;

// @achetes_ensemble | Quels jeux se retrouvent le plus souvent dans le même panier ?
MATCH (a:Jeu)<-[:CONTIENT]-(p:Panier {achete: true})-[:CONTIENT]->(b:Jeu)
WHERE a.id < b.id
RETURN a.nom AS jeu, b.nom AS avec, count(p) AS paniers
ORDER BY paniers DESC, a.id, b.id
LIMIT 5;

// @chemin_entre_clients | Par quels jeux passe-t-on du client 2 au client 3 ?
MATCH chemin = shortestPath((a:Client {id: 2})-[:A_REMPLI|CONTIENT*..8]-(b:Client {id: 3}))
RETURN [n IN nodes(chemin) | coalesce(n.nom, 'panier ' + n.id)] AS etapes;
