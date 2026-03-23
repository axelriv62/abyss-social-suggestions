# Abyss Social - Databases & recommendation system
*By LONGELIN Bylel, NOTTEAU Romain, RIVIERE Axel, TRIPOGNEZ Quentin (BUT3 APP)*

---

## Management
You can see the issues and the work done for them on GitLab using this [link](https://gitlab.univ-artois.fr/abyss-social/databases-recommendations/-/issues?sort=created_date&state=all&first_page_size=20).

---

## Databases

### MongoDB
The MongoDB initialization in `src/mongo/init.py` creates 5 collections with the following properties and indexes:

- `Users` with properties: `username` (`string`), `email` (`string`), `profilePicture` (`binary`), `role` (`string`), `friends` (`array<string>`), `groups` (`array<string>`) `pages` (`array<string>`), `usersBanned` (`array<string>`), `groupsBanned` (`array<string>`) and indexes on `username` and `email`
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
