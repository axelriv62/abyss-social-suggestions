from py2neo import Graph

graph = Graph("bolt://localhost:7687", auth=("neo4j", ""))

graph.run("MATCH (n) DETACH DELETE n")

graph.run("""
CREATE (u1:User {id: 1, username: "Alice"})
CREATE (u2:User {id: 2, username: "Bob"})
CREATE (u3:User {id: 3, username: "Charlie"})

CREATE (g1:Group {id: 1, name: "Developers"})
CREATE (g2:Group {id: 2, name: "Gamers"})

CREATE (p1:Page {id: 1, name: "Neo4j"})
CREATE (p2:Page {id: 2, name: "Tech News"})
""")

graph.run("""
MATCH (u1:User {id: 1}), (u2:User {id: 2})
CREATE (u1)-[:FRIEND]->(u2),
       (u2)-[:FRIEND]->(u1)
""")

graph.run("""
MATCH (u:User {id: 1}), (g:Group {id: 1})
CREATE (u)-[:MEMBER_OF]->(g)
""")

graph.run("""
MATCH (u:User {id: 3}), (g:Group {id: 2})
CREATE (u)-[:MEMBER_OF]->(g)
""")

graph.run("""
MATCH (u:User {id: 2}), (p:Page {id: 1})
CREATE (u)-[:FOLLOWS]->(p)
""")

result = graph.run("MATCH (n) RETURN n")
for record in result:
    print(record)