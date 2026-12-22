-- Une table par question posée. Dans Cassandra, on ne joint pas : on range les données dans l'ordre où elles seront lues.
-- Avec les dix tables relationnelles recopiées telles quelles, chercher les paniers d'un client demanderait ALLOW FILTERING,
-- c'est-à-dire interroger tous les nœuds.
-- La clé de partition, entre doubles parenthèses, décide quel nœud range la ligne.

-- Trois copies de chaque donnée, réparties entre les nœuds. SimpleStrategy est réservée aux essais.
CREATE KEYSPACE IF NOT EXISTS boutique WITH replication = {'class': 'NetworkTopologyStrategy', 'dc1': 3};

-- Quels sont les paniers de ce client, du plus récent au plus ancien ?
CREATE TABLE IF NOT EXISTS boutique.paniers_par_client (
  id_client      int,
  date_creation  date,
  id_panier      int,
  achete         boolean,
  date_achat     date,
  paiement       text,
  total          decimal,
  PRIMARY KEY ((id_client), date_creation, id_panier)
) WITH CLUSTERING ORDER BY (date_creation DESC, id_panier DESC);

-- Que contient ce panier ? Le nom du jeu est recopié pour éviter une seconde lecture.
CREATE TABLE IF NOT EXISTS boutique.lignes_par_panier (
  id_panier      int,
  id_jeu         int,
  nom_jeu        text,
  quantite       int,
  prix_unitaire  decimal,
  PRIMARY KEY ((id_panier), id_jeu)
);

-- Quelles ventes ce mois-ci ? Une partition par mois, triée par jour.
CREATE TABLE IF NOT EXISTS boutique.ventes_par_mois (
  mois        text,
  date_achat  date,
  id_panier   int,
  id_client   int,
  total       decimal,
  PRIMARY KEY ((mois), date_achat, id_panier)
);

-- La fiche d'un jeu, avec ses genres et ses consoles dans la même ligne.
CREATE TABLE IF NOT EXISTS boutique.jeux (
  id           int PRIMARY KEY,
  nom          text,
  editeur      text,
  date_sortie  date,
  prix         decimal,
  stock        int,
  genres       set<text>,
  consoles     set<text>
);

-- La fiche d'un client.
CREATE TABLE IF NOT EXISTS boutique.clients (
  id                int PRIMARY KEY,
  prenom            text,
  nom               text,
  pays              text,
  email             text,
  telephone         text,
  date_inscription  date
);
