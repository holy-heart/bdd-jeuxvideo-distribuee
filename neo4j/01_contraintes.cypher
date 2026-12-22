// Une clé par type de nœud. Neo4j 5 : chaque contrainte crée aussi l'index qui accélère l'import.
CREATE CONSTRAINT client_id IF NOT EXISTS FOR (n:Client) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT panier_id IF NOT EXISTS FOR (n:Panier) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT jeu_id IF NOT EXISTS FOR (n:Jeu) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT editeur_id IF NOT EXISTS FOR (n:Editeur) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT console_id IF NOT EXISTS FOR (n:Console) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT genre_id IF NOT EXISTS FOR (n:Genre) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT promotion_id IF NOT EXISTS FOR (n:Promotion) REQUIRE n.id IS UNIQUE;
CREATE INDEX panier_date_achat IF NOT EXISTS FOR (n:Panier) ON (n.date_achat);
