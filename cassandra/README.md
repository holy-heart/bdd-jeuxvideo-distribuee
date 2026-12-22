# Le cluster Cassandra

## Les quatre machines virtuelles

Le cluster a été monté sur quatre machines virtuelles Ubuntu Server, avec VirtualBox. Dans chacune, on règle `/etc/cassandra/cassandra.yaml` :

| Réglage | Valeur | Rôle |
|---|---|---|
| `cluster_name` | `JeuxCluster` | identique partout, sinon la machine est refusée |
| `seeds` | `192.168.1.1` | l'adresse de la première machine, que les autres contactent pour rejoindre le cluster |
| `listen_address`, `broadcast_address` | l'adresse de la machine | échanges entre machines |
| `rpc_address` | `0.0.0.0` | accepter les clients sur toutes les interfaces |
| `broadcast_rpc_address` | l'adresse de la machine | l'adresse donnée aux clients |
| `endpoint_snitch` | `GossipingPropertyFileSnitch` | connaître le centre de données de chaque machine |

`nodetool status` affiche `UN` devant chaque machine en marche et rattachée au cluster. La première machine sert seulement de point d'entrée : une fois le cluster formé, toutes jouent le même rôle.

Ce dépôt ne contient pas de mesures faites sur ces machines. Pour refaire un cluster de quatre nœuds sur un seul ordinateur, voir le [guide d'exécution](../docs/execution.md).

## Des tables pensées pour Cassandra

| Copier le modèle relationnel | Choix retenu | Pourquoi |
|---|---|---|
| dix tables | cinq tables, une par question | sans jointure, une copie des tables ne répond qu'aux recherches par identifiant |
| `WHERE id_client = 1 ALLOW FILTERING` | partition par client | `ALLOW FILTERING` interroge toutes les machines |
| dates en texte | type `date` | trier et filtrer par période |
| `SimpleStrategy` | `NetworkTopologyStrategy` | `SimpleStrategy` ignore les centres de données |

Chaque donnée existe en trois copies.
