"""Sync MongoDB → Neo4j via Change Streams."""

from pymongo import MongoClient
from py2neo import Graph
from src import user_consts as consts
import threading

mongo_db = MongoClient(consts.MONGO_URI)[consts.MONGO_DB]
neo4j = Graph("bolt://localhost:7687")


def sync_users(change):
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        neo4j.run("MERGE (u:User {mongo_id: $id}) SET u.username = $username",
                  id=doc_id, username=doc.get("username", ""))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]
        if "username" in updated:
            neo4j.run("MATCH (u:User {mongo_id: $id}) SET u.username = $username",
                      id=doc_id, username=updated["username"])

    elif op == "delete":
        neo4j.run("MATCH (u:User {mongo_id: $id}) DETACH DELETE u", id=doc_id)


def sync_groups(change):
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        neo4j.run("MERGE (g:Group {mongo_id: $id}) SET g.name = $name",
                  id=doc_id, name=doc.get("name", ""))

    elif op == "delete":
        neo4j.run("MATCH (g:Group {mongo_id: $id}) DETACH DELETE g", id=doc_id)


def watch(collection_name, handler):
    print(f"Watching {collection_name}...")
    for change in mongo_db[collection_name].watch(full_document="updateLookup"):
        try:
            handler(change)
            print(f"[{collection_name}] {change['operationType']} OK")
        except Exception as e:
            print(f"Erreur : {e}")




threads = [
    threading.Thread(target=watch, args=("Users", sync_users)),
    threading.Thread(target=watch, args=("Groups", sync_groups)),
    threading.Thread(target=watch, args=("Pages", sync_groups)),
]

for t in threads:
    t.start()

for t in threads:
    t.join()