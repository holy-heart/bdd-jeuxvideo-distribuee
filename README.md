# Boutique de jeux vidéo : une base de données, quatre moteurs

Une boutique en ligne doit encaisser sans se tromper, rester ouverte si une machine tombe, et savoir quels jeux recommander. Aucune base de données ne fait tout cela aussi bien. Ce projet part d'un modèle relationnel et le fait évoluer, besoin après besoin, avec PostgreSQL, Oracle, Cassandra et Neo4j.

![Un même achat rangé dans les tables de PostgreSQL et Oracle, sur les machines de Cassandra et dans le graphe de Neo4j](docs/images/vue_ensemble.png)

*Clients, jeux et achats sont fictifs. L'achat ci-dessus vient des données fournies.*

## Encaisser : PostgreSQL

Le cœur de la boutique tient en trois tables : un **panier**, ses **lignes** et les **jeux** en stock. Payer un panier doit figer les prix, retirer chaque jeu du stock et enregistrer le paiement. Tout doit réussir, ou rien ne doit changer.

![Les dix tables et leurs relations](docs/images/modele_relationnel.png)

Dix-neuf scénarios couvrent la vie de la boutique : payer un panier, appliquer une promotion, suivre le chiffre d'affaires, refuser un doublon, recommander un jeu. Chacun a son fichier dans [`postgresql/scenarios/`](postgresql/scenarios).

**Le plus intéressant est le paiement.** L'écriture la plus directe vérifie le stock, puis le modifie. Entre les deux, un autre client peut prendre le dernier exemplaire. Avec 20 exemplaires et 10 connexions qui paient en même temps, elle en vend 25 à 29.

![Sur dix essais, le paiement sans verrou vend 25 à 29 exemplaires pour 20 en stock, le paiement avec verrous exactement 20](docs/images/survente.png)

La procédure de la boutique verrouille donc les jeux avant de lire le stock, toujours dans le même ordre pour éviter que deux clients se bloquent l'un l'autre ([`09_valider_panier.sql`](postgresql/scenarios/09_valider_panier.sql)). Une contrainte `stock >= 0` sert de dernier filet ; elle est retirée pour l'essai sans verrou, sinon elle masquerait le problème.

## Aller plus vite : trois requêtes optimisées

![Chiffre d'affaires, historique d'un client et recommandations : de 56 à 192 fois plus rapides](docs/images/optimisations.png)

| Requête | Ce qui ralentit l'écriture directe | Solution | Gain |
|---|---|---|---|
| [Chiffre d'affaires d'un mois](postgresql/scenarios/02_ca_mensuel.sql) | `TO_CHAR` sur la date : aucun index utilisable, 500 000 paniers lus | intervalle de dates et index couvrant | 56 fois |
| Historique d'un client | PostgreSQL n'indexe pas les clés étrangères tout seul | [index](postgresql/02_index.sql) sur les colonnes recherchées | 133 fois |
| [Jeux à recommander](postgresql/scenarios/19_recommandations.sql) | une requête récursive repasse par les mêmes clients | chaque client et chaque jeu visités une seule fois | 192 fois |

Ces durées sont des médianes, après un premier passage qui remplit le cache. Les deux premières portent sur 500 000 paniers et 1,28 million de lignes, la troisième sur 100 000 paniers. Les plans d'exécution sont dans [`resultats/plans/`](resultats/plans).

**Sous charge**, avec 500 000 paniers et un mélange d'achats et de lectures inspiré de TPC-C, PostgreSQL traite 745 opérations par seconde avec une connexion, et environ 1 280 avec quatre ou huit. La machine de test n'a que deux cœurs : au-delà de quatre connexions, elle sature. Ce n'est pas un résultat TPC-C officiel.

## Changer de moteur : Oracle

Les mêmes tables et les mêmes scénarios existent en PL/SQL, dans [`oracle/scenarios/`](oracle/scenarios). Les noms de fichiers sont identiques : on peut les lire côte à côte. Traduire la syntaxe ne suffit pas, car les deux moteurs ne se comportent pas pareil.

| Besoin | PostgreSQL | Oracle | Exemple |
|---|---|---|---|
| Rendre une liste | `RETURNS TABLE` | un curseur `SYS_REFCURSOR` | [03](oracle/scenarios/03_top_ventes.sql) |
| Client introuvable | la variable reste vide | l'erreur `NO_DATA_FOUND` doit être traitée | [04](oracle/scenarios/04_nom_complet.sql) |
| Écrire un déclencheur | une fonction, puis le déclencheur | tout est dans le déclencheur | [15](oracle/scenarios/15_email_unique.sql) |
| Recalculer un total quand ses lignes changent | la table modifiée peut être relue | relecture interdite (`ORA-04091`) : déclencheur composé | [16](oracle/scenarios/16_total_panier.sql) |
| Modifier une table à partir d'une autre | `UPDATE ... FROM` | `MERGE` | [17](oracle/scenarios/17_stock_apres_achat.sql) |

## Rester ouvert : Cassandra

Une seule machine, et la boutique ferme avec elle. Cassandra garde trois copies de chaque donnée, réparties sur un cluster de quatre machines virtuelles.

![Quatre machines, trois copies : une machine peut tomber sans que les données disparaissent](docs/images/cluster_cassandra.png)

En échange, on renonce aux jointures. Les données sont rangées selon la question posée : une table pour « les paniers d'un client », une autre pour « les ventes d'un mois ». Chaque lecture s'adresse alors à une seule partition au lieu d'interroger tout le cluster ([`01_schema.cql`](cassandra/01_schema.cql)). La configuration des quatre machines est décrite dans [`cassandra/`](cassandra).

## Suivre les liens : Neo4j

« Quels jeux ont acheté les clients qui ont les mêmes goûts ? » En SQL, chaque étape demande une nouvelle jointure. Dans un graphe, on suit les liens.

![À gauche, chaque table devient un nœud. À droite, les tables de liaison deviennent des liens](docs/images/modele_graphe.png)

Transformer chaque table en nœud ne suffit pas : trois d'entre elles ne servent qu'à relier les autres. Ici, dix tables deviennent sept types de nœuds et six types de liens. Dix requêtes portent sur les ventes, le stock, les promotions et le chiffre d'affaires ([`03_requetes.cypher`](neo4j/03_requetes.cypher)). Trois autres montrent ce que le graphe rend simple : recommander, trouver les jeux achetés ensemble, relier deux clients ([`04_exploration.cypher`](neo4j/04_exploration.cypher)).

## Les données

Un script Python crée une boutique fictive, identique à chaque lancement : quelques jeux font l'essentiel des ventes, les achats montent en fin d'année et certains prix changent avec le temps.

| Taille | Clients | Jeux | Paniers | Lignes au total |
|---|---|---|---|---|
| `petit`, fournie | 1 000 | 100 | 3 000 | 12 114 |
| `moyen` | 10 000 | 1 000 | 100 000 | 369 759 |
| `grand` | 50 000 | 2 000 | 500 000 | 1 840 735 |

Le chargement utilise `COPY`, et les index sont créés après : les lignes de la taille `grand` sont copiées dans PostgreSQL en 19 secondes. Sept contrôles vérifient ensuite les totaux, les dates et les prix.

## Essayer

Il faut Python 3.11 ou plus récent, et un PostgreSQL 14 ou plus récent avec une base vide nommée `boutique`. Copiez `env.example` en `.env` et indiquez-y votre mot de passe.

```bash
pip install -r requirements.txt
python -m outils.charger_postgresql --taille petit
python -m mesures.concurrence
```

La deuxième commande vide la base indiquée, puis charge les données : elle affiche sept fois « OK ». La troisième refait l'essai des 20 exemplaires.

Les autres commandes, les tests et les trois autres moteurs sont décrits dans le [guide d'exécution](docs/execution.md).

## Ce qui est testé

- **PostgreSQL 16 :** 27 tests vérifient les scénarios et les données. Toutes les mesures de cette page viennent de [`resultats/`](resultats).
- **Oracle, Cassandra et Neo4j :** les tests vérifient que les scripts correspondent au schéma et aux données, sans les exécuter. Cette page ne donne donc aucune comparaison de vitesse entre les moteurs. Le script de mesure sous charge accepte PostgreSQL et Oracle.

## Contexte

Projet personnel : modéliser une boutique, générer ses données, écrire ses scénarios en PL/pgSQL, les porter sous Oracle, déployer Cassandra sur quatre machines virtuelles, puis passer au graphe.
