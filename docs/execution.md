# Guide d'exécution

Toutes les commandes se lancent depuis la racine du dépôt.

## PostgreSQL

| Étape | Commande |
|---|---|
| Créer les données d'une taille | `python donnees/generer.py --taille moyen` |
| Charger la base | `python -m outils.charger_postgresql --taille moyen` |
| Refaire l'essai de survente | `python -m mesures.concurrence` |
| Mesurer les optimisations 1 et 2, avec la taille `grand` | `python -m mesures.optimisations` |
| Mesurer l'optimisation 3, avec la taille `moyen` (environ cinq minutes) | `python -m mesures.optimisations --recommandations` |
| Mesurer la boutique sous charge | `python -m mesures.charge --connexions 1 4 8` |
| Redessiner les figures | `python docs/figures.py` |

Vos mesures vont dans `mes_resultats/` : celles du README, dans `resultats/`, ne sont pas remplacées.

`mesures.charge` ajoute des paniers à la base : rechargez-la avant une nouvelle mesure.

### Tests

Créez une seconde base vide, par exemple `boutique_test`, et indiquez-la dans `POSTGRES_TEST_URL`. **Elle est effacée à chaque lancement.** Puis :

```bash
python -m pytest
```

Sans cette base, seuls les tests qui n'en ont pas besoin sont lancés.

## Avec Docker

`docker-compose.yml` décrit une base par profil. Le fichier `.env` doit exister.

**PostgreSQL**

```bash
docker compose --profile postgresql up -d
python -m outils.charger_postgresql --taille petit
```

**Oracle**, avec `pip install oracledb`

```bash
docker compose --profile oracle up -d
python -m outils.charger_oracle --taille petit
python -m mesures.charge --base oracle
```

Le chargement refuse de continuer si une procédure ne compile pas, et affiche l'erreur. Pour comparer les deux moteurs, chargez la même taille dans chacun et lancez `mesures.charge` sur la même machine : les résultats s'ajoutent dans `mes_resultats/charge.json`.

**Neo4j**, avec `pip install neo4j`

```bash
docker compose --profile neo4j up -d
python -m outils.charger_neo4j --taille petit
```

Huit totaux du graphe sont comparés aux fichiers de départ. Les requêtes se lancent ensuite dans le navigateur, sur http://localhost:7474.

**Cassandra**, quatre nœuds, environ 6 Go de mémoire

```bash
python -m outils.preparer_cassandra --taille petit
docker compose --profile cassandra up -d
docker compose exec noeud1 cqlsh -f /scripts/01_schema.cql
docker compose exec noeud1 cqlsh -f /scripts/02_import.cql
docker compose exec noeud1 cqlsh -f /scripts/03_requetes.cql
```

Pour voir la tolérance aux pannes, arrêtez un nœud avec `docker compose stop noeud4`, puis relancez la dernière commande.

Quatre conteneurs sur un seul ordinateur montrent le fonctionnement du cluster, pas ses performances sur de vraies machines séparées.
