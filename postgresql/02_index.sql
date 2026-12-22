-- PostgreSQL n'indexe pas les clés étrangères tout seul. Chaque index répond à une recherche des scénarios.

CREATE UNIQUE INDEX ux_client_email ON client (LOWER(email));                  -- 15 : pas deux comptes pour un courriel
CREATE INDEX ix_panier_client ON panier (id_client);                           -- 01, 12, 19 : les paniers d'un client
CREATE INDEX ix_panier_date_achat ON panier (date_achat) INCLUDE (total) WHERE achete;   -- 02 : chiffre d'affaires d'une période
CREATE INDEX ix_ligne_jeu ON ligne_panier (id_jeu) INCLUDE (id_panier);        -- 18, 19 : qui a acheté ce jeu ?
CREATE INDEX ix_jeu_editeur ON jeu (id_editeur);                               -- 13 : catalogue d'un éditeur
