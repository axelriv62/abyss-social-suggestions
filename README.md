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

### Initialization
The MongoDB initialization in `src/mongo/init.py` creates 5 collections

The Neo4j initialization in `src/neo4j/init.py` creates 3 node labels and 4 relationship types.

### Schemas
```plantuml
@startuml
package "MongoDB" {
    class Users {
        **_id**: ObjectId
        **username**: string (unique)
        **email**: string (unique)
        **role**: string ["USER", "ADMIN"]
        **profilePicture**: binData
        **friends[]**: ObjectId[]
        **groups[]**: ObjectId[]
        **pages[]**: ObjectId[]
        **usersBanned[]**: ObjectId[]
        **created_at**: Date
    }

    class Posts {
        **_id**: ObjectId
        **userId**: ObjectId
        **content**: string
        **created_at**: Date
    }

    class Comments {
        **_id**: ObjectId
        **userId**: ObjectId
        **postId**: ObjectId
        **content**: string
        **created_at**: Date
    }

    class Groups {
        **_id**: ObjectId
        **name**: string
        **tags[]**: string[]
        **posts[]**: ObjectId[]
        **created_at**: Date
    }

    class Pages {
        **_id**: ObjectId
        **name**: string
        **tags[]**: string[]
        **posts[]**: ObjectId[]
        **created_at**: Date
    }

    Users "1" --> "*" Posts : userId
    Users "1" --> "*" Comments : userId
    Posts "1" --> "*" Comments : postId
    Users "*" --> "*" Groups : groups[]
    Users "*" --> "*" Pages : pages[]
    Groups "1" --> "*" Posts : posts[]
    Pages "1" --> "*" Posts : posts[]
}

package "Neo4j" {
    class User {
        **user_id**: string
        **username**: string
    }

    class Group {
        **group_id**: string
        **name**: string
    }

    class Page {
        **page_id**: string
        **name**: string
    }

    User --> User : |FRIENDS|
    User --> User : |BANNED|
    User --> Group : |MEMBER|
    User --> Page : |FOLLOWS|
}
@enduml
```