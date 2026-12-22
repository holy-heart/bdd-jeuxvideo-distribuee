-- Fichiers produits par « python -m outils.preparer_cassandra ». Le dossier /donnees est celui monté par docker-compose.yml.
COPY boutique.clients (id, prenom, nom, pays, email, telephone, date_inscription) FROM '/donnees/clients.csv' WITH HEADER = TRUE;
COPY boutique.jeux (id, nom, editeur, date_sortie, prix, stock, genres, consoles) FROM '/donnees/jeux.csv' WITH HEADER = TRUE;
COPY boutique.paniers_par_client (id_client, date_creation, id_panier, achete, date_achat, paiement, total) FROM '/donnees/paniers_par_client.csv' WITH HEADER = TRUE;
COPY boutique.lignes_par_panier (id_panier, id_jeu, nom_jeu, quantite, prix_unitaire) FROM '/donnees/lignes_par_panier.csv' WITH HEADER = TRUE;
COPY boutique.ventes_par_mois (mois, date_achat, id_panier, id_client, total) FROM '/donnees/ventes_par_mois.csv' WITH HEADER = TRUE;
