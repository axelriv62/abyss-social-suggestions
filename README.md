# Abyss Social - Databases & recommendation system
*By LONGELIN Bylel, NOTTEAU Romain, RIVIERE Axel, TRIPOGNEZ Quentin (BUT3 APP)*

---

## Management
You can see the issues and the work done for them on GitLab using this [link](https://gitlab.univ-artois.fr/abyss-social/databases-recommendations/-/issues?sort=created_date&state=all&first_page_size=20).

---

## Databases

### MongoDB
The MongoDB initialization in `src/mongo/init.py` creates 5 collections with the following properties and indexes:

- `Users` with properties: `username` (`string`), `email` (`string`), `friends` (`array<string>`), `groups` (`array<string>`) `pages` (`array<string>`)
- `Posts` with properties `idUser` (`string`), `content` (`string`) 
- `Comments` with properties `postId` (`string`), `content` (`string`)
- `Groups` with properties `name` (`string`), `tags` (`array<string>`), `posts` (`array<string>`)
- `Pages` with properties `name` (`string`), `tags` (`array<string>`), `posts` (`array<string>`) 

---

### Neo4j
The Neo4j initialization in `src/neo4j/init.py` creates 3 node labels and 3 relationship types.

#### Node labels
- `User` with properties: `id` (`integer`), `username` (`string`)
- `Group` with properties: `id` (`integer`), `name` (`string`)
- `Page` with properties: `id` (`integer`), `name` (`string`)

#### Relationship types
- `(:User)-[:FRIEND]->(:User)`
- `(:User)-[:MEMBER_OF]->(:Group)`
- `(:User)-[:FOLLOWS]->(:Page)`
