// Des dix tables à sept types de nœuds et six types de relations.
// Une table de liaison (ligne_panier, jeu_genre, jeu_console) devient une relation : c'est elle qui porte la quantité et le prix.
// Les fichiers CSV sont ceux de donnees/, placés dans le dossier d'import de Neo4j.

LOAD CSV WITH HEADERS FROM 'file:///editeur.csv' AS l
MERGE (n:Editeur {id: toInteger(l.id)}) SET n.nom = l.nom, n.region = l.region, n.date_creation = date(l.date_creation);

LOAD CSV WITH HEADERS FROM 'file:///console.csv' AS l
MERGE (n:Console {id: toInteger(l.id)}) SET n.nom = l.nom;

LOAD CSV WITH HEADERS FROM 'file:///genre.csv' AS l
MERGE (n:Genre {id: toInteger(l.id)}) SET n.nom = l.nom;

LOAD CSV WITH HEADERS FROM 'file:///promotion.csv' AS l
MERGE (n:Promotion {id: toInteger(l.id)}) SET n.nom = l.nom, n.taux_remise = toFloat(l.taux_remise);

LOAD CSV WITH HEADERS FROM 'file:///client.csv' AS l
CALL { WITH l
  MERGE (n:Client {id: toInteger(l.id)})
  SET n.prenom = l.prenom, n.nom = l.nom, n.pays = l.pays, n.email = l.email, n.telephone = l.telephone, n.date_inscription = date(l.date_inscription)
} IN TRANSACTIONS OF 10000 ROWS;

LOAD CSV WITH HEADERS FROM 'file:///jeu.csv' AS l
MATCH (e:Editeur {id: toInteger(l.id_editeur)})
MERGE (n:Jeu {id: toInteger(l.id)})
SET n.nom = l.nom, n.date_sortie = date(l.date_sortie), n.prix = toFloat(l.prix), n.stock = toInteger(l.stock)
MERGE (n)-[:EDITE_PAR]->(e);

LOAD CSV WITH HEADERS FROM 'file:///jeu_console.csv' AS l
MATCH (j:Jeu {id: toInteger(l.id_jeu)}), (c:Console {id: toInteger(l.id_console)})
MERGE (j)-[:DISPONIBLE_SUR]->(c);

LOAD CSV WITH HEADERS FROM 'file:///jeu_genre.csv' AS l
MATCH (j:Jeu {id: toInteger(l.id_jeu)}), (g:Genre {id: toInteger(l.id_genre)})
MERGE (j)-[:DU_GENRE]->(g);

LOAD CSV WITH HEADERS FROM 'file:///panier.csv' AS l
CALL { WITH l
  MATCH (c:Client {id: toInteger(l.id_client)}), (r:Promotion {id: toInteger(l.id_promotion)})
  MERGE (p:Panier {id: toInteger(l.id)})
  SET p.date_creation = date(l.date_creation), p.achete = l.achete = 'true', p.date_achat = date(l.date_achat), p.paiement = l.paiement, p.total = toFloat(l.total)
  MERGE (c)-[:A_REMPLI]->(p)
  MERGE (p)-[:BENEFICIE_DE]->(r)
} IN TRANSACTIONS OF 10000 ROWS;

LOAD CSV WITH HEADERS FROM 'file:///ligne_panier.csv' AS l
CALL { WITH l
  MATCH (p:Panier {id: toInteger(l.id_panier)}), (j:Jeu {id: toInteger(l.id_jeu)})
  MERGE (p)-[c:CONTIENT]->(j)
  SET c.quantite = toInteger(l.quantite), c.prix_unitaire = toFloat(l.prix_unitaire)
} IN TRANSACTIONS OF 10000 ROWS;
