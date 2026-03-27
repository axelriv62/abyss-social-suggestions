# Abyss Social - Databases & recommendation system
*By LONGELIN Bylel, NOTTEAU Romain, RIVIERE Axel, TRIPOGNEZ Quentin (BUT3 APP)*

---

## Management
You can see the issues and the work done for them on GitLab using this [link](https://gitlab.univ-artois.fr/abyss-social/databases-recommendations/-/issues?sort=created_date&state=all&first_page_size=20).

### Issues

| ID | Titre | Assigné                                         |
|----|-------|-------------------------------------------------|
| 1 | Mise en place du schéma Mongo | Romain Notteau                                  |
| 2 | Manipulation des données avec pymongo | Romain Notteau                                  |
| 3 | Mise en place du schéma Neo4j | Bylel Longelin                                  |
| 4 | Manipulation des données avec py2neo | Quentin Tripognez                               |
| 5 | Synchronisation de Neo4j avec Mongo | Axel Rivière, Bylel Longelin, Quentin Tripognez |
| 6 | Génération aléatoire de données pour Mongo | Romain Notteau                                  |
| 7 | Génération aléatoire de données pour Neo4j | Bylel Longelin                                  |
| 8 | Mise en place des scénarios de recommendations | Tout le monde                                   |
| 9 | Mise en place des recommandations 1-hop | Bylel Longelin                                  |
| 10 | Mise en place des recommandations k-hop | Romain Notteau                                  |
| 11 | Mise en place des recommandations avec liens négatifs | Quentin Tripognez                               |
| 12 | Mise en place de la similarité de Jaccard | Romain Notteau                                  |
| 13 | Mise en place d'un service web | Romain Notteau                                  |
| 14 | Mise en place des prédictions à évaluation simple | Bylel Longelin                                  |
| 15 | Optimisation de Mongo après les travaux des jours 1 et 2 | Un peu tout le monde                            |
| 16 | Optimisation de Neo4j après les travaux des jours 1 et 2 | Quentin Tripognez                               |
| 17 | Mise en place de l'optimisation par hyperparamètres | Axel Rivière                                    |
| 18 | Mise en place des prédictions à évaluation plus poussée avec la validation croisée | **Non réalisé**                                 |
| 19 | Optimisation pour la recommandation après les travaux des jours 1, 2 et un peu du 3 | Un peu tout le monde                            |
| 20 | Exportation du graphe en CSV | Quentin Tripognez                               |
| 21 | Résumé des commentaires et posts | Axel Rivière, Bylel Longelin (pas terminé)      |
| 22 | Mise en place des requêtes du chatbot | Axel Rivière, Bylel Longelin                    |
| 23 | Mise en place des recommandations du chatbot | Axel Rivière, Bylel Longelin                    |
| 24 | Déploiement du service (Dockerfile, Nomad, GitLab CI + données de test) | Quentin Tripognez, Axel Rivière (pas terminé)   |

---

## Databases

### MongoDB
The MongoDB initialization in `src/mongo/init.py` creates 5 collections with the following properties and indexes:

- `Users` with properties: `username` (`string`), `email` (`string`), `profilePicture` (`binary`), `role` (`string`), `friends` (`array<string>`), `groups` (`array<string>`) `pages` (`array<string>`), `usersBanned` (`array<string>`) and indexes on `username` and `email`
- `Posts` with properties `userId` (`string`), `content` (`string`), `likes` (`array<string>`), `dislikes` (`array<string>`) and indexes on `userId`
- `Comments` with properties `postId` (`string`), `content` (`string`) and indexes on `postId`
- `Groups` with properties `name` (`string`), `tags` (`array<string>`), `posts` (`array<string>`) and indexes on `name` and `tags`
- `Pages` with properties `name` (`string`), `tags` (`array<string>`), `posts` (`array<string>`) and indexes on `name` and `tags`

---

### Neo4j
The Neo4j initialization in `src/neo4j/init.py` creates 3 node labels and 4 relationship types.

#### Node labels
- `User` with properties: `id` (`integer`), `username` (`string`)
- `Group` with properties: `id` (`integer`), `name` (`string`)
- `Page` with properties: `id` (`integer`), `name` (`string`)

#### Relationship types
- `(:User)-[:FRIEND]->(:User)`
- `(:User)-[:BANNED]->(:User)`
- `(:User)-[:MEMBER]->(:Group)`
- `(:User)-[:FOLLOWS]->(:Page)`
