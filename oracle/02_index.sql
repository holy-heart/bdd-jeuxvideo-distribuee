-- Oracle n'indexe pas non plus les clés étrangères tout seul.

CREATE UNIQUE INDEX ux_client_email ON client (LOWER(email));
CREATE INDEX ix_panier_client ON panier (id_client);
CREATE INDEX ix_panier_date_achat ON panier (date_achat, achete, total);       -- pas d'index partiel ni INCLUDE dans Oracle
CREATE INDEX ix_ligne_jeu ON ligne_panier (id_jeu, id_panier);
CREATE INDEX ix_jeu_editeur ON jeu (id_editeur);
