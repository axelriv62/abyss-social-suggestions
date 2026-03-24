"""
This module synchronizes MongoDB collections with Neo4j.
It watches for changes in the "Users", "Groups", and "Pages" collections and updates the corresponding nodes in Neo4j accordingly.
Each collection is handled in a separate thread to ensure real-time synchronization without blocking the main application.
"""

from src.mongo.init import db
from src.neo4j.utils import create_user, update_user, delete_user, create_group, delete_group, create_page, delete_page

import threading


def sync_users(change) -> None:
    """
    Synchronize user changes from MongoDB to Neo4j. This function handles insertions, updates, and deletions of user documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        create_user(user_id=doc_id, username=doc.get("username", ""))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]
        update_user(user_id=doc_id, updates=updated)

    elif op == "delete":
        delete_user(doc_id)


def sync_groups(change) -> None:
    """
    Synchronize group changes from MongoDB to Neo4j. This function handles insertions and deletions of group documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        tags = doc.get("tags", [])
        create_group(group_id=doc_id, name=doc.get("name", ""), tags=tags)

    elif op == "delete":
        delete_group(doc_id)


def sync_pages(change) -> None:
    """
    Synchronize page changes from MongoDB to Neo4j. This function handles insertions and deletions of page documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        tags = doc.get("tags", [])
        create_page(page_id=doc_id, name=doc.get("name", ""), tags=tags)

    elif op == "delete":
        delete_page(doc_id)


def watch(collection_name, handler) -> None:
    """
    Watch a MongoDB collection for changes and call the handler function for each change.
    :param collection_name: The name of the MongoDB collection to watch (string).
    :param handler: The function to call for each change event, which takes the change document as an argument (function).
    """
    print(f"Watching {collection_name}...")
    for change in db[collection_name].watch(full_document="updateLookup"):
        try:
            handler(change)
            print(f"[{collection_name}] {change['operationType']} OK")
        except Exception as e:
            print(f"Erreur : {e}")


threads = [
    threading.Thread(target=watch, args=("Users", sync_users)),
    threading.Thread(target=watch, args=("Groups", sync_groups)),
    threading.Thread(target=watch, args=("Pages", sync_pages)),
]

for t in threads:
    t.start()

for t in threads:
    t.join()
